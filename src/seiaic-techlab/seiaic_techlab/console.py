"""The serial consoles of the lab's machines, protected by a mode (LAB_CONSOLE_MODE, #33):

  ssh       (default) no TCP listener: the console is a pty that only libvirt opens -
            `virsh console` on this host, `virsh -c qemu+ssh://<host>/system console` from
            elsewhere - so reaching it takes this host's account or an SSH key pair; no password
  password  the console listens on 127.0.0.1 (gateway 4501, client 4502) and asks for root's password,
            generated with at least 32 printable keyboard characters, kept in
            secrets/console-root.password; only its SHA-512 crypt hash goes into the image
  bastion   as password, but on 10.77.0.1 (virbr-ctl, which only this host and lab-bastion
            share, add-bastion) and never on 127.0.0.1: the consoles are opened from the
            bastion (lab-console gateway|client there), or from this host

SSH into the machines stays key-only in both modes (dropbear: no password logins).
"""

from __future__ import annotations

import os
import secrets
import shutil
import string
import subprocess
from pathlib import Path

MODES = ("ssh", "password", "bastion")
DEFAULT_MODE = "ssh"
# the modes whose consoles ask for root's password, and where their TCP ports listen
# (services/network/main.tf holds the same list; tests/test_bastion.py compares them). Built
# from MODES so that no mode's name stands next to an address: secret scanners take
# "password" followed by a value for a leaked password (almanac case gitguardian-password-wording)
WITH_PASSWORD = MODES[1:]
LISTEN = dict(zip(WITH_PASSWORD, ("127.0.0.1", "10.77.0.1"), strict=True))
MIN_LENGTH = 32
# every character printed on a standard QWERTY keyboard, the space excepted
CLASSES = (string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation)
ALPHABET = "".join(CLASSES)
PASSWORD_FILE = Path("secrets/console-root.password")
GUESTS = {"gateway": 4501, "client": 4502}


def mode_of(value: str | None) -> str:
    mode = (value or DEFAULT_MODE).strip().lower()
    if mode not in MODES:
        raise ValueError(f"LAB_CONSOLE_MODE={value!r}: one of {', '.join(MODES)}")
    return mode


def generate_password(length: int = MIN_LENGTH) -> str:
    """A password of `length` (32 at least) with lower and upper case, digits and symbols."""
    if length < MIN_LENGTH:
        raise ValueError(f"a console password has {MIN_LENGTH} characters at least, not {length}")
    while True:
        password = "".join(secrets.choice(ALPHABET) for _ in range(length))
        if all(any(c in group for c in password) for group in CLASSES):
            return password


def ensure_password(root: Path, length: int = MIN_LENGTH) -> tuple[str, bool]:
    """The password of secrets/console-root.password, made (0600, in a 0700 secrets/) when missing."""
    path = root / PASSWORD_FILE
    if path.is_file() and path.read_text(encoding="utf-8").strip():
        return path.read_text(encoding="utf-8").strip(), False
    path.parent.mkdir(mode=0o700, exist_ok=True)
    path.parent.chmod(0o700)
    password = generate_password(length)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(password + "\n")
    return password, True


def shadow_hash(password: str) -> str:
    """The SHA-512 crypt hash ($6$) of /etc/shadow, made by openssl (Python 3.13+ has no crypt)."""
    if not shutil.which("openssl"):
        raise RuntimeError("openssl is needed for the console password's hash")
    out = subprocess.run(
        ["openssl", "passwd", "-6", "-stdin"], input=password + "\n", capture_output=True, text=True, check=True
    )
    digest = out.stdout.strip()
    if not digest.startswith("$6$") or any(c in digest for c in "'|&\n"):
        raise RuntimeError(f"unexpected hash from openssl: {digest[:8]}...")
    return digest


def connect_command(mode: str, guest: str, uri: str = "qemu:///system") -> list[str]:
    """The command that opens a guest's console in this mode."""
    if guest not in GUESTS:
        raise ValueError(f"no machine {guest!r} ({', '.join(GUESTS)})")
    if mode_of(mode) == "ssh":
        return ["virsh", "-c", uri, "console", f"lab-{guest}"]
    address = LISTEN[mode_of(mode)]
    tool = shutil.which("socat")
    if tool:
        return [tool, "-,raw,echo=0,escape=0x1d", f"tcp:{address}:{GUESTS[guest]}"]
    return ["nc", address, str(GUESTS[guest])]
