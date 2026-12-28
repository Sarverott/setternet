"""The Android bridge against a fake device (no ADB, no network)."""

import pytest

pytest.importorskip("adb_shell")

from seiaic_techlab import android  # noqa: E402


class FakeDevice:
    def __init__(self, host, port, props=None):
        self.address, self.commands, self.keys, self.closed = (host, port), [], None, False
        self.props = props or {"ro.product.model": "Pixel Lab", "ro.build.version.release": "16"}

    def connect(self, rsa_keys=None, auth_timeout_s=None):
        self.keys = rsa_keys

    def shell(self, command, timeout_s=None, read_timeout_s=None, decode=True):
        self.commands.append(command)
        if command.startswith("getprop "):
            return self.props.get(command.split(" ", 1)[1], "") + "\n"
        return f"ran: {command}"

    def close(self):
        self.closed = True


@pytest.fixture
def made(tmp_path):
    devices = []

    def factory(host, port):
        devices.append(FakeDevice(host, port))
        return devices[-1]

    return tmp_path, factory, devices


def test_addresses():
    assert android.parse_address("127.0.0.1") == ("127.0.0.1", 5555)
    assert android.parse_address("10.88.0.60:5556") == ("10.88.0.60", 5556)
    assert android.parse_address("[fd00::1]:5557") == ("fd00::1", 5557)
    assert android.parse_address("fd00::2") == ("fd00::2", 5555)


def test_key_made_once_and_private(tmp_path):
    path, new = android.ensure_key(tmp_path)
    assert new and path.stat().st_mode & 0o777 == 0o600 and (tmp_path / "secrets/adbkey.pub").is_file()
    assert android.ensure_key(tmp_path) == (path, False)


def test_shell_and_info(made):
    root, factory, devices = made
    assert android.shell(root, "127.0.0.1", ["echo", "a b"], factory=factory) == "ran: echo 'a b'"
    assert devices[-1].closed and devices[-1].keys
    got = android.info(root, "10.88.0.60", factory=factory)
    assert got["ro.product.model"] == "Pixel Lab" and got["ro.build.version.release"] == "16"


def test_key_from_the_setting(tmp_path):
    other = tmp_path / "hostkey"
    android.ensure_key(tmp_path)  # makes secrets/adbkey
    (tmp_path / "secrets/adbkey").rename(other)
    (tmp_path / "secrets/adbkey.pub").rename(f"{other}.pub")
    (tmp_path / ".env.example").write_text(f"LAB_ANDROID_KEY={other}\n")
    assert android.key_path(tmp_path) == other
    (tmp_path / ".env.example").write_text(f"LAB_ANDROID_KEY={tmp_path}/missing\n")
    with pytest.raises(android.guard.Refused, match="must exist"):
        android.key_path(tmp_path)


def test_an_unauthorized_device_gets_a_clear_message(tmp_path):
    from adb_shell.exceptions import TcpTimeoutException

    class Unauthorized(FakeDevice):
        def connect(self, rsa_keys=None, auth_timeout_s=None):
            raise TcpTimeoutException("Reading from 127.0.0.1:5555 timed out")

    with pytest.raises(android.guard.Refused, match="allow the key on the device"):
        android.shell(tmp_path, "127.0.0.1", ["id"], factory=Unauthorized)
