"""lab-services: its image's source, its seed, what is baked in (add-services-vm, #83)."""

import base64
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from seiaic_techlab import builders, remote

REPO = Path(__file__).resolve().parents[1]
DEBIAN = REPO / builders.DEBIAN


def keypair(tmp_path):
    key = tmp_path / "k"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "lab-services", "-f", str(key)], check=True)
    return key.read_text(), (tmp_path / "k.pub").read_text()


@pytest.fixture
def lab(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    shutil.copy(REPO / ".env.example", root / ".env.example")
    shutil.copytree(DEBIAN, root / builders.DEBIAN)
    secrets = root / "secrets"
    secrets.mkdir()
    private, public = keypair(tmp_path)
    (secrets / "services_host_ed25519").write_text(private)
    (secrets / "services_host_ed25519.pub").write_text(public)
    (secrets / "lab_ed25519.pub").write_text("ssh-ed25519 " + base64.b64encode(b"k" * 51).decode() + " setternet-lab\n")
    return root


def test_the_pinned_source_is_https_and_has_a_checksum():
    source = builders.debian_source(REPO, environ={})
    assert source.url.startswith("https://cloud.debian.org/") and source.filename.endswith(".qcow2")
    assert re.fullmatch(r"[0-9a-f]{128}", source.sha512)


def test_seed_values_are_quoted_and_complete(lab):
    files = {f.path: f.text for f in builders.seed(lab, environ={})}
    assert set(files) == {"user-data", "meta-data", "network-config"}
    assert files["user-data"].startswith("#cloud-config\n")
    assert not builders.PLACEHOLDER.search("".join(files.values()))
    assert '- "10.88.0.20/24"' in files["network-config"]
    private = re.search(r"ed25519_private: (\".*\")", files["user-data"]).group(1)
    assert json.loads(private).startswith(builders.BEGIN + "\n")


def test_seed_takes_another_free_address(lab):
    files = {f.path: f.text for f in builders.seed(lab, environ={"LAB_SERVICES_IP": "10.88.0.21"})}
    assert '- "10.88.0.21/24"' in files["network-config"]


def test_the_bake_depends_on_no_setting():
    text = (DEBIAN / "customize.txt").read_text()
    assert not builders.PLACEHOLDER.search(text)
    for line in text.splitlines():
        if line.startswith("copy-in "):
            assert (DEBIAN / line.split()[1].split(":")[0]).is_file(), line


def test_every_copied_file_is_given_to_root():
    """copy-in keeps the host's uid (1000), which is lab inside the machine (#83)."""
    lines = (DEBIAN / "customize.txt").read_text().splitlines()
    for i, line in enumerate(lines):
        if line.startswith("copy-in "):
            following = " ".join(lines[i + 1:i + 3])
            assert "chown root:root" in following, line


def test_sshd_takes_the_lab_key_only():
    conf = (DEBIAN / "files/sshd-lab.conf").read_text()
    for line in ("PasswordAuthentication no", "PermitRootLogin no", "AuthenticationMethods publickey", "AllowUsers lab"):
        assert line in conf


def test_the_firewall_drops_by_default_and_takes_ssh_from_the_bastion_only():
    rules = (DEBIAN / "files/nftables.conf").read_text()
    assert "policy drop" in rules
    ssh = [line.strip() for line in rules.splitlines() if "dport 22" in line]
    assert ssh == ["ip saddr 10.88.0.10 tcp dport 22 accept"]


def test_svc_has_no_sudo():
    text = (DEBIAN / "customize.txt").read_text()
    svc = [line for line in text.splitlines() if "useradd" in line and " svc" in line][0]
    assert "--groups" not in svc and "nologin" in svc
    assert "svc" not in (DEBIAN / "files/sudoers-lab").read_text().split("#")[-1]


def test_the_machine_has_one_network_the_lab():
    tf = (REPO / "services/services-vm/main.tf").read_text()
    interfaces = re.search(r"interfaces = \[\{(.*?)\}\]", tf, re.S).group(1)
    assert interfaces.count("source =") == 1 and "network = var.lab_network" in interfaces


def test_remote_knows_the_services_vm_as_lab_through_the_bastion(tmp_path):
    shutil.copy(REPO / ".env.example", tmp_path / ".env.example")
    target = remote.targets(tmp_path)["services"]
    assert (target.host, target.jump, target.user) == ("10.88.0.20", "bastion", "lab")


def test_build_script_checks_before_it_opens():
    script = (DEBIAN / "build.sh").read_text()
    assert script.index('sha512sum "$base"') < script.index("virt-customize -a")
    assert "--proto '=https'" in script
