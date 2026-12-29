"""Red team: hostile settings and keys for lab-services' image and seed (add-services-vm, #83)."""

import base64
import shutil
import subprocess
from pathlib import Path

import pytest

from seiaic_techlab import builders
from seiaic_techlab.guard import Refused

from .corpus import INJECTIONS

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def lab(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    shutil.copy(REPO / ".env.example", root / ".env.example")
    shutil.copytree(REPO / builders.DEBIAN, root / builders.DEBIAN)
    secrets = root / "secrets"
    secrets.mkdir()
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(secrets / "services_host_ed25519")], check=True)
    (secrets / "lab_ed25519.pub").write_text("ssh-ed25519 " + base64.b64encode(b"k" * 51).decode() + " lab")
    return root


SHA = "a" * 128


@pytest.mark.parametrize("url", [
    "http://cloud.debian.org/images/x.qcow2", "ftp://cloud.debian.org/x.qcow2", "file:///etc/x.qcow2",
    "https://user:pw@cloud.debian.org/x.qcow2", "https://cloud.debian.org/x.qcow2?redirect=evil",
    "https://cloud.debian.org/../x.qcow2", "https://cloud.debian.org/x.raw", "https://cloud.debian.org/x.qcow2#",
    "https://cloud.debian.org/x.qcow2; reboot", "https://cloud.debian.org/x.qcow2\nhttps://evil/y.qcow2", "",
])
def test_hostile_image_urls(lab, url):
    with pytest.raises(Refused):
        builders.debian_source(lab, environ={"LAB_DEBIAN_IMAGE": url, "LAB_DEBIAN_IMAGE_SHA512": SHA})


@pytest.mark.parametrize("sha", ["", "a" * 127, "a" * 129, "A" * 128, "g" * 128, "a" * 64, "a" * 128 + "\n" + "b"])
def test_malformed_checksums(lab, sha):
    with pytest.raises(Refused):
        builders.debian_source(lab, environ={"LAB_DEBIAN_IMAGE_SHA512": sha})


@pytest.mark.parametrize("address", [
    "192.168.1.5", "10.88.0.1", "10.88.0.10", "10.88.0.50", "10.88.0.0", "10.88.0.255", "10.88.0.150",
    "10.88.1.20", "10.088.0.20", "10.88.0.20/24", "10.88.0.20\nlab: x", '10.88.0.20"', "", *INJECTIONS,
])
def test_hostile_services_addresses(lab, address):
    with pytest.raises(Refused):
        builders.seed(lab, environ={"LAB_SERVICES_IP": address})


@pytest.mark.parametrize("line", [
    'ssh-ed25519 AAAA lab"\nruncmd: [reboot]', "ssh-ed25519 AAAA lab\nssh-ed25519 BBBB evil",
    'command="reboot" ssh-ed25519 AAAA', "ssh-rsa AAAAB3 lab", "",
])
def test_hostile_lab_keys_in_the_seed(lab, line):
    (lab / "secrets/lab_ed25519.pub").write_text(line)
    with pytest.raises(Refused):
        builders.seed(lab, environ={})


# key armours assembled at run time: a scanner would take the literal for a leaked key
RSA = " ".join(("RSA", "PRIVATE", "KEY"))


@pytest.mark.parametrize("private", [
    "not a key", f"{builders.BEGIN}\nAAAA\nruncmd: [reboot]\n{builders.END}",
    f"-----BEGIN {RSA}-----\nAAAA\n-----END {RSA}-----", "",
])
def test_hostile_host_keys(lab, private):
    (lab / "secrets/services_host_ed25519").write_text(private)
    with pytest.raises(Refused):
        builders.seed(lab, environ={})


def test_a_seed_placeholder_without_a_check_is_refused():
    with pytest.raises(Refused):
        builders.render_yaml("x: @UNCHECKED@\n", {"UNCHECKED": "1"})
