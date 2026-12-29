"""The first-boot files of the OpenWrt images (seiaic_techlab.builders, #80)."""

import base64
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from seiaic_techlab import builders, console
from seiaic_techlab.guard import Refused

REPO = Path(__file__).resolve().parents[1]


def wg_key(seed: int) -> str:
    return base64.b64encode(bytes([seed]) * 32).decode()


@pytest.fixture
def lab(tmp_path):
    """A copy of the parts the builder reads: .env.example, the templates, the secrets."""
    shutil.copy(REPO / ".env.example", tmp_path / ".env.example")
    shutil.copytree(REPO / builders.BUILDER, tmp_path / builders.BUILDER)
    secrets = tmp_path / "secrets"
    secrets.mkdir()
    (secrets / "wg-gateway.key").write_text(wg_key(1) + "\n")
    (secrets / "wg-peer.pub").write_text(wg_key(2) + "\n")
    (secrets / "lab_ed25519.pub").write_text("ssh-ed25519 " + base64.b64encode(b"k" * 51).decode() + " setternet-lab\n")
    return tmp_path


def by_path(files):
    return {f.path: f for f in files}


def test_gateway_files_have_every_value_and_no_placeholder(lab):
    files = by_path(builders.files(lab, "gateway", environ={}))
    assert set(files) == {"etc/uci-defaults/99-setternet", "etc/setternet/config.uci", "etc/dropbear/authorized_keys"}
    batch = files["etc/setternet/config.uci"].text
    assert "@" not in batch.replace("@system", "").replace("@dnsmasq", "").replace("@wireguard_wg0", "").replace("@zone", "").replace("@forwarding", "").replace("@rule", "").replace("@dropbear", "")
    assert "set network.wan.ipaddr='192.168.150.2'" in batch
    assert f"set network.wg0.private_key='{wg_key(1)}'" in batch
    assert "add_list network.@wireguard_wg0[-1].allowed_ips='10.200.0.0/24'" in batch
    assert not any(line.startswith("#") or not line.strip() for line in batch.splitlines())
    assert files["etc/setternet/config.uci"].mode == 0o600


def test_the_first_boot_script_holds_no_value(lab):
    script = by_path(builders.files(lab, "client", environ={}))["etc/uci-defaults/99-setternet"].text
    assert not builders.PLACEHOLDER.search(script)
    assert script == (REPO / builders.BUILDER / "first-boot.sh").read_text()


def test_lists_and_options_become_their_own_lines(lab):
    env = {"LAB_WG_ALLOWED_IPS": "10.200.0.0/24, 0.0.0.0/0", "LAB_WG_DNS": "10.200.0.1"}
    batch = by_path(builders.files(lab, "gateway", environ=env))["etc/setternet/config.uci"].text
    assert "add_list network.@wireguard_wg0[-1].allowed_ips='0.0.0.0/0'" in batch
    assert "set dhcp.@dnsmasq[0].noresolv='1'" in batch
    assert "add_list dhcp.@dnsmasq[0].server='10.200.0.1'" in batch


def test_password_mode_bakes_the_hash_and_the_login(lab):
    digest = console.shadow_hash("x" * 32) if shutil.which("openssl") else "$6$salt$" + "a" * 86
    files = by_path(builders.files(lab, "client", environ={"LAB_CONSOLE_MODE": "password"}, digest=digest))
    assert files["etc/setternet/root.hash"].text == digest + "\n"
    assert "set system.@system[0].ttylogin='1'" in files["etc/setternet/config.uci"].text
    with pytest.raises(Refused):
        builders.files(lab, "client", environ={"LAB_CONSOLE_MODE": "password"})


def test_ssh_mode_has_no_hash(lab):
    files = by_path(builders.files(lab, "client", environ={"LAB_CONSOLE_MODE": "ssh"}))
    assert "etc/setternet/root.hash" not in files
    assert "ttylogin" not in files["etc/setternet/config.uci"].text


def test_write_keeps_directories_open_and_secrets_private(lab, tmp_path):
    into = tmp_path / "files"
    builders.write(builders.files(lab, "gateway", environ={}), into)
    assert oct((into / "etc").stat().st_mode & 0o777) == "0o755"
    assert oct((into / "etc/setternet/config.uci").stat().st_mode & 0o777) == "0o600"


def test_endpoint_forms():
    assert builders.endpoint("192.168.150.1:51820") == ("192.168.150.1", "51820")
    assert builders.endpoint("vpn.example.org:443") == ("vpn.example.org", "443")
    assert builders.endpoint("[2001:db8::1]:51820") == ("2001:db8::1", "51820")


@pytest.mark.skipif(not shutil.which("sh"), reason="no sh")
def test_first_boot_script_parses():
    subprocess.run(["sh", "-n", str(REPO / builders.BUILDER / "first-boot.sh")], check=True)


def test_templates_hold_no_shell():
    for role in builders.ROLES:
        text = (REPO / builders.BUILDER / role / "config.uci").read_text()
        for line in text.splitlines():
            if line.strip() and not line.startswith("#"):
                assert re.match(r"(set|add_list|add|delete) ", line), line
