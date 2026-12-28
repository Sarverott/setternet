"""The red team against remote commands (OpenSpec change add-remote-command)."""

import pytest

pytest.importorskip("paramiko")

from seiaic_techlab import guard, remote  # noqa: E402

from . import corpus  # noqa: E402


def test_unknown_host_key_refused(ssh_lab):
    with pytest.raises(remote.HostKeyUnknown):
        remote.run(ssh_lab.root, "gateway", ["echo", "x"], ssh_lab.machines)
    assert ssh_lab.gateway.commands == []



def test_impostor_refused(ssh_lab):
    from conftest import FakeMachine

    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    impostor = FakeMachine(ssh_lab.key)
    machines = dict(ssh_lab.machines, gateway=remote.Target("127.0.0.1", impostor.port))
    # pin the real key under the impostor's address, as if it took the gateway's place
    real = remote.pinned(ssh_lab.root, "gateway", ssh_lab.machines)
    assert real
    remote.forget(ssh_lab.root, "gateway", ssh_lab.machines)
    import paramiko

    keys = paramiko.HostKeys()
    keys.add(f"[127.0.0.1]:{impostor.port}", ssh_lab.gateway.host_key.get_name(), ssh_lab.gateway.host_key)
    keys.save(str(ssh_lab.root / "secrets/known_hosts"))
    with pytest.raises(remote.HostKeyChanged):
        remote.run(ssh_lab.root, "gateway", ["echo", "secret"], machines)
    with pytest.raises(remote.HostKeyChanged):
        remote.trust(ssh_lab.root, "gateway", machines)
    assert impostor.commands == []
    impostor.close()


@pytest.mark.parametrize("sample", corpus.INJECTIONS)
def test_injection_arrives_as_one_argument(ssh_lab, sample):
    import shlex

    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    remote.run(ssh_lab.root, "gateway", ["echo", sample], ssh_lab.machines)
    assert shlex.split(ssh_lab.gateway.commands[-1]) == ["echo", sample]


@pytest.mark.parametrize("sample", corpus.NAMES)
def test_machine_names_checked(ssh_lab, sample):
    with pytest.raises(guard.Refused):
        remote.run(ssh_lab.root, sample, ["echo"], ssh_lab.machines)


def test_timeout_stops_a_hung_command(ssh_lab):
    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    with pytest.raises(remote.CommandTimeout):
        remote.run(ssh_lab.root, "gateway", ["sleep"], ssh_lab.machines, timeout=1.0)


def test_flood_is_cut(ssh_lab):
    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    result = remote.run(ssh_lab.root, "gateway", ["flood"], ssh_lab.machines, cap=100_000)
    assert result.truncated and len(result.stdout) <= 100_000


def test_no_password_is_ever_offered(ssh_lab):
    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    remote.run(ssh_lab.root, "gateway", ["echo"], ssh_lab.machines)
    assert ssh_lab.gateway.password_attempts == 0


def test_missing_key_refused_before_connecting(ssh_lab):
    (ssh_lab.root / "secrets/lab_ed25519").unlink()
    with pytest.raises(guard.Refused, match="task lab:secrets"):
        remote.run(ssh_lab.root, "gateway", ["echo"], ssh_lab.machines)
    assert ssh_lab.gateway.commands == []
