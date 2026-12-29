"""lab-bastion: its image's source, its seed, what is baked in, and what it changes for the
rest of the lab (add-bastion, #86)."""

import base64
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from redteam.bastion_checks import console_listen, console_listen_is_safe, ctl_attachments, tofu_files
from seiaic_techlab import builders, console, remote

REPO = Path(__file__).resolve().parents[1]
ALPINE = REPO / builders.ALPINE
FILES = ALPINE / "files"


def keypair(tmp_path, comment="lab-bastion"):
    key = tmp_path / "k"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", comment, "-f", str(key)], check=True)
    return key.read_text(), (tmp_path / "k.pub").read_text()


@pytest.fixture
def lab(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    shutil.copy(REPO / ".env.example", root / ".env.example")
    shutil.copytree(ALPINE, root / builders.ALPINE)
    secrets = root / "secrets"
    secrets.mkdir()
    private, public = keypair(tmp_path)
    (secrets / "bastion_host_ed25519").write_text(private)
    (secrets / "bastion_host_ed25519.pub").write_text(public)
    (secrets / "lab_ed25519.pub").write_text("ssh-ed25519 " + base64.b64encode(b"k" * 51).decode() + " setternet-lab\n")
    return root


# --- the image -----------------------------------------------------------------------------


def test_the_pinned_source_is_https_and_has_a_checksum():
    source = builders.alpine_source(REPO, environ={})
    assert source.url.startswith("https://dl-cdn.alpinelinux.org/alpine/") and source.filename.endswith(".qcow2")
    assert re.fullmatch(r"[0-9a-f]{128}", source.sha512)


def test_build_script_checks_before_it_opens():
    script = (ALPINE / "build.sh").read_text()
    assert script.index('sha512sum "$base"') < script.index("virt-resize") < script.index("virt-customize -a")
    assert "--proto '=https'" in script


def test_the_bake_depends_on_no_setting():
    text = (ALPINE / "customize.txt").read_text()
    assert not builders.PLACEHOLDER.search(text)
    for line in text.splitlines():
        if line.startswith("copy-in "):
            assert (ALPINE / line.split()[1].split(":")[0]).is_file(), line


def test_every_copied_file_is_given_to_root():
    """copy-in keeps the host's uid (1000), which is lab inside the machine (almanac copy-in-keeps-host-uid)."""
    lines = (ALPINE / "customize.txt").read_text().splitlines()
    for i, line in enumerate(lines):
        if line.startswith("copy-in "):
            assert "chown root:root" in " ".join(lines[i + 1:i + 3]), line


def test_users_lab_and_gate_and_no_other_way_to_root():
    text = (ALPINE / "customize.txt").read_text()
    assert "userdel --remove alpine" in text
    assert "rm -f /etc/doas.d/wheel.conf" in text
    gate = [line for line in text.splitlines() if "useradd" in line and " gate" in line][0]
    assert "nologin" in gate and "--groups" not in gate
    rules = [line for line in (FILES / "doas-lab.conf").read_text().splitlines() if line and not line.startswith("#")]
    assert rules == ["permit nopass lab as root"]


def test_sshd_keys_only_one_identity_and_a_router_to_ssh_only():
    conf = (FILES / "sshd-lab.conf").read_text()
    for line in ("PasswordAuthentication no", "PermitRootLogin no", "AuthenticationMethods publickey", "AllowUsers lab",
                 "HostKey /etc/ssh/ssh_host_ed25519_key", "AllowTcpForwarding local", "PermitOpen *:22",
                 "AllowAgentForwarding no", "PermitTunnel no"):
        assert line in conf.splitlines(), line
    assert [line for line in conf.splitlines() if line.startswith("HostKey")] == ["HostKey /etc/ssh/ssh_host_ed25519_key"]
    assert "sshd_disable_keygen" in (ALPINE / "customize.txt").read_text()


def test_the_firewall_lets_the_host_ssh_and_the_lab_log_and_ask_the_time():
    rules = (FILES / "nftables.nft").read_text()
    assert rules.count("policy drop") == 2  # input and forward
    ssh = [line.strip() for line in rules.splitlines() if "dport 22" in line]
    assert ssh == ['iifname "eth1" ip saddr 10.77.0.1 tcp dport 22 accept']
    assert 'iifname "eth0" ip saddr 10.88.0.0/24 tcp dport 514 accept' in rules
    assert 'iifname "eth0" ip saddr 10.88.0.0/24 udp dport 123 accept' in rules
    # the rate of each sender is held before anything is accepted
    assert rules.index("limit rate over") < rules.index("ct state established")


def test_rsyslog_files_by_sender_address_and_caps_lines():
    conf = (FILES / "rsyslog.conf").read_text()
    assert 'maxMessageSize="8k"' in conf and 'discardTruncatedMsg="on"' in conf
    assert "/var/log/lab/%fromhost-ip:::secpath-replace%/" in conf
    assert "%hostname%" not in conf.lower() and "%programname%" not in conf.lower()
    assert 'compatibility.defaults.secure="strict"' in conf


def test_chrony_serves_the_lab_only():
    conf = (FILES / "chrony.conf").read_text()
    assert [line for line in conf.splitlines() if line.startswith("allow")] == ["allow 10.88.0.0/24"]
    assert "cmdport 0" in conf and "local stratum 10" in conf


def test_services_start_after_cloud_init_and_are_not_restarted_by_it():
    assert 'rc_after="cloud-init"' in (ALPINE / "customize.txt").read_text()
    assert "rc-service" not in (ALPINE / "seed/user-data").read_text()


# --- the seed ------------------------------------------------------------------------------


def test_seed_values_are_quoted_and_complete(lab):
    files = {f.path: f.text for f in builders.bastion_seed(lab, environ={})}
    assert set(files) == {"user-data", "meta-data", "network-config"}
    assert files["user-data"].startswith("#cloud-config\n")
    assert not builders.PLACEHOLDER.search("".join(files.values()))
    private = re.search(r"ed25519_private: (\".*\")", files["user-data"]).group(1)
    assert json.loads(private).startswith(builders.BEGIN + "\n")
    assert 'content: "pool pool.ntp.org iburst\\n"' in files["user-data"]
    assert "- 10.88.0.10/24" in files["network-config"] and "- 10.77.0.10/24" in files["network-config"]


def test_seed_takes_another_upstream(lab):
    files = {f.path: f.text for f in builders.bastion_seed(lab, environ={"LAB_NTP_UPSTREAM": "192.0.2.123"})}
    assert 'content: "pool 192.0.2.123 iburst\\n"' in files["user-data"]


def test_the_vault_is_root_s_and_each_reader_s():
    seed = (ALPINE / "seed/user-data").read_text()
    assert '[chmod, "0711", /srv/vault]' in seed
    assert '[install, -d, -o, gate, -g, gate, -m, "0700", /srv/vault/gate]' in seed
    assert "nodev,nosuid,noexec" in seed and "overwrite: false" in seed


# --- the machine and the networks ----------------------------------------------------------


def test_only_the_bastion_is_on_virbr_ctl():
    assert ctl_attachments(tofu_files()) == ["services/bastion/main.tf"]
    root = (REPO / "services/main.tf").read_text()
    assert root.count("module.network.ctl_network") == 1
    block = re.search(r'module "bastion" \{(.*?)\n\}', root, re.S).group(1)
    assert "ctl_network = module.network.ctl_network" in block


def test_the_bastion_keeps_its_vault_and_logs_disks():
    tf = (REPO / "services/bastion/main.tf").read_text()
    for name in ("vault", "logs"):
        block = re.search(rf'resource "libvirt_volume" "{name}" \{{(.*?)\n\}}', tf, re.S).group(1)
        assert "replace_triggered_by" not in block and "backing_store" not in block


def test_the_consoles_listen_where_console_py_says():
    tf = (REPO / "services/network/main.tf").read_text()
    listen = console_listen(tf)
    assert listen == console.LISTEN
    assert console_listen_is_safe(listen)
    assert '"bastion"' in re.search(r"condition\s*=\s*contains\((.*?)\)", tf).group(1)


def test_console_mode_bastion():
    assert console.mode_of("bastion") == "bastion"
    assert "bastion" in console.WITH_PASSWORD
    assert console.connect_command("bastion", "gateway")[-1] in ("tcp:10.77.0.1:4501", "4501")


def test_remote_jumps_through_the_bastion(tmp_path):
    shutil.copy(REPO / ".env.example", tmp_path / ".env.example")
    machines = remote.targets(tmp_path)
    assert (machines["bastion"].host, machines["bastion"].jump, machines["bastion"].user) == ("10.77.0.10", None, "lab")
    assert machines["client"].jump == "bastion" and machines["services"].jump == "bastion"
    assert machines["gateway"].jump is None  # over virbr-wan: the way in when the bastion is down


def test_lab_machines_take_ssh_from_the_bastion_only():
    rules = (REPO / builders.DEBIAN / "files/nftables.conf").read_text()
    assert [line.strip() for line in rules.splitlines() if "dport 22" in line] == ["ip saddr 10.88.0.10 tcp dport 22 accept"]
    for role in builders.ROLES:
        batch = (REPO / builders.BUILDER / role / "config.uci").read_text()
        assert "set firewall.@rule[-1].src_ip='!10.88.0.10'" in batch
        assert "set firewall.@rule[-1].target='DROP'" in batch


def test_lab_machines_log_to_and_take_time_from_the_bastion():
    for role in builders.ROLES:
        batch = (REPO / builders.BUILDER / role / "config.uci").read_text()
        for line in ("set system.@system[0].log_ip='10.88.0.10'", "set system.@system[0].log_proto='tcp'",
                     "add_list system.ntp.server='10.88.0.10'"):
            assert line in batch, (role, line)
    debian = REPO / builders.DEBIAN / "files"
    assert 'target="10.88.0.10"' in (debian / "rsyslog-lab.conf").read_text()
    assert "NTP=10.88.0.10" in (debian / "timesyncd-lab.conf").read_text().splitlines()
    assert "FallbackNTP=" in (debian / "timesyncd-lab.conf").read_text().splitlines()


def test_the_bastion_key_is_pinned_before_it_boots():
    script = (REPO / "scripts/setup/lab-secrets.sh").read_text()
    assert "host_key bastion 10.77.0.10" in script


def test_the_host_answers_for_its_ctl_address_on_virbr_ctl_only():
    rules = (REPO / "scripts/setup/host-firewall.nft").read_text()
    assert 'ip daddr 10.77.0.1 iifname != { "virbr-ctl", "lo" } drop' in rules
    lines = [line.strip() for line in rules.splitlines() if line.strip().startswith('iifname "virbr-ctl"')]
    assert lines[-1] == 'iifname "virbr-ctl" drop'
    assert any("tcp dport { 4501, 4502 }" in line and "ip saddr 10.77.0.10" in line for line in lines)
