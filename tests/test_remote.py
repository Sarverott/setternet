"""Remote commands against fake machines in the test process (tests/conftest.py)."""

import pytest

pytest.importorskip("paramiko")

from seiaic_techlab import remote  # noqa: E402


def test_trust_then_run(ssh_lab):
    fp, new = remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    assert new and fp.startswith("SHA256:")
    assert (ssh_lab.root / "secrets/known_hosts").stat().st_mode & 0o777 == 0o600
    assert remote.trust(ssh_lab.root, "gateway", ssh_lab.machines) == (fp, False)
    result = remote.run(ssh_lab.root, "gateway", ["echo", "hello world"], ssh_lab.machines)
    assert result.exit_status == 0 and result.stdout == b"echo 'hello world'"
    assert remote.pinned(ssh_lab.root, "gateway", ssh_lab.machines)[0].endswith(fp)


def test_exit_status_and_stderr(ssh_lab):
    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    result = remote.run(ssh_lab.root, "gateway", ["fail"], ssh_lab.machines)
    assert result.exit_status == 7 and result.stderr == b"it failed\n"


def test_jump_through_the_gateway(ssh_lab):
    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    remote.trust(ssh_lab.root, "client", ssh_lab.machines)
    result = remote.run(ssh_lab.root, "client", ["echo", "via"], ssh_lab.machines)
    assert result.stdout == b"echo via"
    assert ("127.0.0.1", ssh_lab.client.port) in ssh_lab.gateway.forwards
    assert ssh_lab.client.commands == ["echo via"]


def test_forget(ssh_lab):
    remote.trust(ssh_lab.root, "gateway", ssh_lab.machines)
    assert remote.forget(ssh_lab.root, "gateway", ssh_lab.machines) is True
    assert remote.forget(ssh_lab.root, "gateway", ssh_lab.machines) is False
    assert remote.pinned(ssh_lab.root, "gateway", ssh_lab.machines) == []
