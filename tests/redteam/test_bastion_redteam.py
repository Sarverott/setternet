"""Red team: hostile settings, OpenTofu files and log archives against lab-bastion (add-bastion, #86)."""

import base64
import io
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

from seiaic_techlab import builders, console, logs
from seiaic_techlab.guard import Refused

from .bastion_checks import console_listen_is_safe, ctl_attachments
from .corpus import INJECTIONS, TRAVERSALS

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def lab(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    shutil.copy(REPO / ".env.example", root / ".env.example")
    shutil.copytree(REPO / builders.ALPINE, root / builders.ALPINE)
    secrets = root / "secrets"
    secrets.mkdir()
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(secrets / "bastion_host_ed25519")], check=True)
    (secrets / "lab_ed25519.pub").write_text("ssh-ed25519 " + base64.b64encode(b"k" * 51).decode() + " lab")
    return root


SHA = "a" * 128


@pytest.mark.parametrize("url", [
    "http://dl-cdn.alpinelinux.org/x.qcow2", "https://user:pw@dl-cdn.alpinelinux.org/x.qcow2",
    "https://dl-cdn.alpinelinux.org/x.qcow2?x=1", "https://dl-cdn.alpinelinux.org/../x.qcow2",
    "https://dl-cdn.alpinelinux.org/x.iso", "https://dl-cdn.alpinelinux.org/x.qcow2\nhttps://evil/y.qcow2", "",
])
def test_hostile_image_urls(lab, url):
    with pytest.raises(Refused):
        builders.alpine_source(lab, environ={"LAB_ALPINE_IMAGE": url, "LAB_ALPINE_IMAGE_SHA512": SHA})


@pytest.mark.parametrize("sha", ["", "a" * 127, "A" * 128, "a" * 128 + "\nb"])
def test_malformed_checksums(lab, sha):
    with pytest.raises(Refused):
        builders.alpine_source(lab, environ={"LAB_ALPINE_IMAGE_SHA512": sha})


@pytest.mark.parametrize("upstream", [
    "", "pool.ntp.org iburst\nserver evil", "a b", "pool.ntp.org\nallow 0.0.0.0/0", "pool.ntp.org;reboot",
    "-pool", "pool.ntp.org\"", "http://pool.ntp.org", *INJECTIONS,
])
def test_hostile_ntp_upstreams(lab, upstream):
    with pytest.raises(Refused):
        builders.bastion_seed(lab, environ={"LAB_NTP_UPSTREAM": upstream})


@pytest.mark.parametrize("line", [
    "server evil iburst\n", "pool a b iburst\n", "pool x iburst\nallow all\n", "pool x iburst", "pool \"x\" iburst\n",
])
def test_ntp_line_check(line):
    with pytest.raises(Refused):
        builders.ntp_source(line)


def test_a_host_key_that_is_not_one(lab):
    (lab / "secrets/bastion_host_ed25519").write_text("not a key\n")
    with pytest.raises(Refused):
        builders.bastion_seed(lab, environ={})


def test_another_machine_on_virbr_ctl():
    """An OpenTofu file attaching any machine but the bastion to virbr-ctl is found (task check fails)."""
    hostile = '''
resource "libvirt_domain" "spy" {
  devices = {
    interfaces = [
      { source = { network = { network = var.lab_network } } },
      { source = { network = { network = var.ctl_network } } },
    ]
  }
}
'''
    assert ctl_attachments({"services/spy/main.tf": hostile}) == ["services/spy/main.tf"]
    direct = hostile.replace("var.ctl_network", "libvirt_network.ctl.name")
    assert ctl_attachments({"services/network/main.tf": direct}) == ["services/network/main.tf"]


# (loopback mode's address, bastion mode's address); None leaves the mode out
@pytest.mark.parametrize("addresses", [
    ("127.0.0.1", "127.0.0.1"), ("127.0.0.1", "0.0.0.0"), ("0.0.0.0", "10.77.0.1"),
    ("127.0.0.1", "::"), ("127.0.0.1", "10.88.0.1"), ("127.0.0.1", None),
])
def test_a_console_on_another_address(addresses):
    listen = {mode: address for mode, address in zip(console.WITH_PASSWORD, addresses) if address is not None}
    assert not console_listen_is_safe(listen)


# --- the logs pulled from the bastion ------------------------------------------------------


def archive(*members: tarfile.TarInfo, data: bytes = b"line\n") -> bytes:
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w") as tar:
        for member in members:
            if member.isfile():
                member.size = len(data)
                tar.addfile(member, io.BytesIO(data))
            else:
                tar.addfile(member)
    return out.getvalue()


def entry(name: str, kind: bytes = tarfile.REGTYPE, link: str = "") -> tarfile.TarInfo:
    info = tarfile.TarInfo(name)
    info.type, info.linkname = kind, link
    return info


@pytest.fixture
def cache_root(tmp_path):
    shutil.copy(REPO / ".env.example", tmp_path / ".env.example")
    return tmp_path


@pytest.mark.parametrize("name", [
    *(t + "/2026-12-29.log" for t in TRAVERSALS), "../10.88.0.1/2026-12-29.log", "/10.88.0.1/2026-12-29.log",
    "./10.88.0.1/../../x.log", "./10.88.0.1/2026-12-29.log/../../x", "./1.1.1.1/2026-12-29.log",
    "./10.88.1.1/2026-12-29.log", "./10.88.0.01/2026-12-29.log", "./10.88.0.1/today.log",
    "./10.88.0.1/2026-12-29.sh", "./lost+found/x", "./10.88.0.1/sub/2026-12-29.log",
])
def test_hostile_names_in_the_archive_are_skipped(cache_root, name):
    pulled = logs.unpack(cache_root, archive(entry(name)))
    assert pulled.written == [] and len(pulled.skipped) == 1  # (a NUL ends a name inside tar)
    assert not any(p.is_file() for p in cache_root.rglob("*") if p.name != ".env.example")


@pytest.mark.parametrize("kind,link", [
    (tarfile.SYMTYPE, "/etc/passwd"), (tarfile.LNKTYPE, "/etc/passwd"), (tarfile.CHRTYPE, ""), (tarfile.FIFOTYPE, ""),
])
def test_links_and_devices_are_skipped(cache_root, kind, link):
    pulled = logs.unpack(cache_root, archive(entry("./10.88.0.1/2026-12-29.log", kind, link)))
    assert pulled.written == [] and pulled.skipped


def test_a_claimed_name_does_not_move_a_file(cache_root):
    """A line saying it is lab-gateway, sent by lab-client, stays in lab-client's file."""
    pulled = logs.unpack(cache_root, archive(entry("./10.88.0.50/2026-12-29.log"), data=b"lab-gateway forged: hi\n"))
    assert pulled.written == [cache_root / "data/logs-cache/client/2026-12-29.log"]
    assert not (cache_root / "data/logs-cache/gateway").exists()


def test_a_symlink_planted_in_the_cache_is_not_followed(cache_root, tmp_path):
    outside = tmp_path / "outside"
    outside.write_text("keep\n")
    target = cache_root / "data/logs-cache/gateway"
    target.mkdir(parents=True)
    (target / "2026-12-29.log").symlink_to(outside)
    with pytest.raises(OSError):
        logs.unpack(cache_root, archive(entry("./10.88.0.1/2026-12-29.log")))
    assert outside.read_text() == "keep\n"


def test_not_an_archive(cache_root):
    with pytest.raises(Refused):
        logs.unpack(cache_root, b"\x00garbage" * 100)


def test_a_pull_bigger_than_the_cap_writes_nothing(cache_root):
    from seiaic_techlab.remote import Result

    def run(*_args, **_kw):
        return Result(0, archive(entry("./10.88.0.1/2026-12-29.log")), b"", True)

    with pytest.raises(Refused):
        logs.pull(cache_root, run=run)
    assert not (cache_root / "data/logs-cache").exists()
