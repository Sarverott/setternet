"""Red team: settings that try to run commands on an OpenWrt machine's first boot (#80).

The first way pasted settings into a shell script that ran as root on the gateway; a
setting with a quote in it became a command. Every sample here must stop the build.
"""

import base64
import shutil
from pathlib import Path

import pytest

from seiaic_techlab import builders
from seiaic_techlab.guard import Refused

from .corpus import INJECTIONS

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def lab(tmp_path):
    shutil.copy(REPO / ".env.example", tmp_path / ".env.example")
    shutil.copytree(REPO / builders.BUILDER, tmp_path / builders.BUILDER)
    secrets = tmp_path / "secrets"
    secrets.mkdir()
    (secrets / "wg-gateway.key").write_text(base64.b64encode(b"\x01" * 32).decode())
    (secrets / "wg-peer.pub").write_text(base64.b64encode(b"\x02" * 32).decode())
    (secrets / "lab_ed25519.pub").write_text("ssh-ed25519 " + base64.b64encode(b"k" * 51).decode() + " lab")
    return tmp_path


SETTINGS = ["LAB_WAN_IP", "LAB_WAN_GATEWAY", "LAB_WG_ADDRESS", "LAB_WG_ENDPOINT", "LAB_WG_ALLOWED_IPS",
            "LAB_WG_DNS", "LAB_WG_PEER_PUBLIC_KEY"]
UCI_BREAKOUTS = ["1.1.1.1'\nset firewall.@zone[0].input='ACCEPT", "10.0.0.1' ; '", "10.0.0.1\\'", "10.0.0.1\r\nx"]


@pytest.mark.parametrize("setting", SETTINGS)
@pytest.mark.parametrize("hostile", INJECTIONS + UCI_BREAKOUTS)
def test_hostile_setting_stops_the_build(lab, setting, hostile):
    with pytest.raises(Refused):
        builders.files(lab, "gateway", environ={setting: hostile})


@pytest.mark.parametrize("hostile", INJECTIONS + UCI_BREAKOUTS)
def test_hostile_value_after_a_valid_one(lab, hostile):
    """A valid address with a tail must not pass as the address."""
    with pytest.raises(Refused):
        builders.files(lab, "gateway", environ={"LAB_WG_DNS": "10.200.0.1" + hostile})


@pytest.mark.parametrize("key", [
    "", "short", base64.b64encode(b"\x01" * 31).decode() + "==", base64.b64encode(b"\x01" * 33).decode(),
    base64.b64encode(b"\x01" * 32).decode()[:-1] + "'", "$(reboot)" + "A" * 35 + "=",
])
def test_bad_wireguard_keys(lab, key):
    (lab / "secrets/wg-gateway.key").write_text(key)
    with pytest.raises(Refused):
        builders.files(lab, "gateway", environ={})


@pytest.mark.parametrize("line", [
    'command="reboot" ssh-ed25519 AAAA lab', "ssh-rsa AAAAB3Nza lab", "ssh-ed25519 AAAA lab\nssh-ed25519 BBBB evil",
    "ssh-ed25519 not*base64 lab", "",
])
def test_bad_ssh_keys(lab, line):
    (lab / "secrets/lab_ed25519.pub").write_text(line)
    with pytest.raises(Refused):
        builders.files(lab, "client", environ={})


@pytest.mark.parametrize("digest", [
    "$6$salt$" + "a" * 85 + "|", "$1$salt$abc", "x'; reboot; '", "$6$salt$" + "a" * 86 + "\nroot::0:",
    "$6$sa|t$" + "a" * 86,
])
def test_bad_password_hashes(lab, digest):
    with pytest.raises(Refused):
        builders.files(lab, "client", environ={"LAB_CONSOLE_MODE": "password"}, digest=digest)


def test_a_placeholder_without_a_check_is_refused():
    with pytest.raises(Refused):
        builders.render("set a.b.c='@NOT_CHECKED@'", {"NOT_CHECKED": "1"})


def test_a_placeholder_without_a_value_is_refused():
    with pytest.raises(Refused):
        builders.render("set a.b.c='@WAN_IP@'", {})


@pytest.mark.parametrize("role", ["../gateway", "gateway; id", "server", ""])
def test_unknown_roles(lab, role):
    with pytest.raises(Refused):
        builders.files(lab, role, environ={})
