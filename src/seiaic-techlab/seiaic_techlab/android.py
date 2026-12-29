"""Android devices over ADB, in pure Python (OpenSpec change add-android-bridge).

Phones and emulators are test guests too. adb-shell talks the ADB protocol itself, so
neither the SDK's adb server nor its binaries are needed. The rules, and why:

- **Private and loopback devices only** (`guard.private_address`): ADB gives a shell, and an
  ADB port open on the internet belongs to someone else.
- **The lab's own key** (`secrets/adbkey`, made when missing, 0600): the device asks its user
  to allow this key once; no other key is offered.
- **Arguments quoted** for the device's shell (`guard.remote_command`).
- **Bounded**: a connection timeout, a command timeout and an output cap.
- **Output is data**: escape sequences taken out before printing.

adb-shell (with rsa) is the `android` extra, imported only inside the functions below.
"""

from __future__ import annotations

import os
from pathlib import Path

from . import config, guard

KEY = Path("secrets/adbkey")
CAP = 1024 * 1024
INFO_PROPS = ("ro.product.manufacturer", "ro.product.model", "ro.build.version.release", "ro.build.version.sdk")


def parse_address(text: str) -> tuple[str, int]:
    """`host[:port]` (port 5555 by default), the host loopback or private."""
    guard.no_control(text, "device")
    if text.startswith("["):  # [IPv6]:port
        host, _, rest = text[1:].partition("]")
        port = rest[1:] if rest.startswith(":") else "5555"
    elif text.count(":") == 1:
        host, port = text.split(":")
    else:  # a name, IPv4, or a bare IPv6 address
        host, port = text, "5555"
    if not port.isdigit() or not 1 <= int(port) <= 65535:
        raise guard.Refused(f"device {text!r:.60}: port 1-65535")
    guard.private_address(host)
    return host, int(port)


def ensure_key(root: Path) -> tuple[Path, bool]:
    """The lab's ADB key pair (secrets/adbkey, .pub), made when missing."""
    from adb_shell.auth.keygen import keygen

    path = root / KEY
    if path.is_file() and (root / f"{KEY}.pub").is_file():
        return path, False
    path.parent.mkdir(mode=0o700, exist_ok=True)
    keygen(str(path))
    os.chmod(path, 0o600)
    return path, True


def key_path(root: Path) -> Path:
    """The key offered: LAB_ANDROID_KEY when set (e.g. ~/.android/adbkey, which an emulator of
    this host already trusts), else the lab's own secrets/adbkey."""
    chosen = config.get(root, "LAB_ANDROID_KEY", "")
    if not chosen:
        return ensure_key(root)[0]
    path = Path(chosen).expanduser()
    if not path.is_file() or not Path(f"{path}.pub").is_file():
        raise guard.Refused(f"LAB_ANDROID_KEY: {path} and its .pub must exist")
    return path


def _signer(root: Path):
    from adb_shell.auth.sign_pythonrsa import PythonRSASigner

    path = key_path(root)
    return PythonRSASigner(Path(f"{path}.pub").read_text(), path.read_text())


def connect(root: Path, device: str, timeout: float = 10.0, factory=None):
    """A device connected with the lab's key; `factory(host, port)` makes the transport
    (adb-shell's AdbDeviceTcp by default; tests give a fake)."""
    host, port = parse_address(device)
    if factory is None:
        from adb_shell.adb_device import AdbDeviceTcp

        def factory(h, p):
            return AdbDeviceTcp(h, p, default_transport_timeout_s=timeout)

    handle = factory(host, port)
    try:
        handle.connect(rsa_keys=[_signer(root)], auth_timeout_s=timeout * 3)
    except Exception as error:  # adb-shell's own exceptions, and the socket's
        handle.close()
        name = type(error).__name__
        if "Timeout" in name or "Auth" in name:
            raise guard.Refused(f"{device}: no answer ({name}); allow the key on the device, or set LAB_ANDROID_KEY") from None
        raise guard.Refused(f"{device}: {name}: {error}") from None
    return handle


def shell(root: Path, device: str, args: list[str], timeout: float = 30.0, factory=None) -> str:
    """`args` on the device's shell, quoted; the output bounded and printable."""
    from .ai import printable

    command = guard.remote_command(args)
    handle = connect(root, device, factory=factory)
    try:
        out = handle.shell(command, timeout_s=timeout, read_timeout_s=timeout, decode=True) or ""
    finally:
        handle.close()
    if len(out) > CAP:
        out = out[:CAP] + "\n[output cut]"
    return printable(out)


def info(root: Path, device: str, factory=None) -> dict[str, str]:
    """A device's maker, model and Android version."""
    return {prop: shell(root, device, ["getprop", prop], factory=factory).strip() for prop in INFO_PROPS}
