"""The red team against the Android bridge (OpenSpec change add-android-bridge)."""

import shlex

import pytest

pytest.importorskip("adb_shell")

from seiaic_techlab import android, guard  # noqa: E402

from . import corpus  # noqa: E402


def never(host, port):
    raise AssertionError(f"no connection may be made, but {host}:{port} was tried")


@pytest.mark.parametrize("sample", corpus.HOSTS + ["8.8.8.8:5555", "[2001:4860:4860::8888]:5555", "127.0.0.1:0", "127.0.0.1:99999", "127.0.0.1:x", "a\nb", "[::1"])
def test_devices_beyond_private_networks_refused(tmp_path, sample):
    with pytest.raises((guard.Refused, ValueError)):
        android.shell(tmp_path, sample, ["id"], factory=never)


@pytest.mark.parametrize("sample", corpus.INJECTIONS)
def test_injections_arrive_as_one_argument(tmp_path, sample):
    seen = []

    class Device:
        def __init__(self, host, port):
            pass

        def connect(self, **kw):
            pass

        def shell(self, command, **kw):
            seen.append(command)
            return ""

        def close(self):
            pass

    android.shell(tmp_path, "127.0.0.1", ["echo", sample], factory=Device)
    assert shlex.split(seen[-1]) == ["echo", sample]


def test_escape_sequences_from_the_device_removed(tmp_path):
    class Device:
        def __init__(self, host, port):
            pass

        def connect(self, **kw):
            pass

        def shell(self, command, **kw):
            return "ok\x1b]52;c;ZXZpbA==\x07\x1b[2J done"

        def close(self):
            pass

    assert android.shell(tmp_path, "127.0.0.1", ["x"], factory=Device) == "ok done"
