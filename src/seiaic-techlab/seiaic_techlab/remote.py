"""Commands on the lab's machines over SSH (OpenSpec change add-remote-command).

The rules, and why:

- **The lab's key only** (`secrets/lab_ed25519`): no password, no agent, no ~/.ssh keys, so
  what runs here does not depend on who is logged in or what their agent holds.
- **Host keys pinned** in `secrets/known_hosts`. An unknown key is refused until a member
  runs `seiaic-techlab ssh trust <machine>`, which shows the fingerprint and records it. A
  changed key is always refused: a new image makes new keys, so after `task lab:up` the
  member runs `ssh forget` and `ssh trust` again, knowingly. (The shell scripts of phase 1
  use StrictHostKeyChecking=no; this replaces them for the control plane.)
- **Argument lists**, each argument quoted for the remote shell (`guard.remote_command`).
- **Bounded**: a timeout and a cap on the output of every call.
- **A jump through the bastion** for machines on virbr-lab (the host has no address there;
  add-bastion). The host reaches lab-bastion directly on virbr-ctl (10.77.0.10), its key
  pinned before it booted; the lab's machines take SSH from the bastion's address only. The
  gateway is also reached over virbr-wan, from the host only: the way in when the bastion is down.

paramiko is the `ssh` extra; it is imported inside the functions that need it.
"""

from __future__ import annotations

import base64
import hashlib
import os
import socket
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from . import config, guard

if TYPE_CHECKING:  # pragma: no cover - for type checkers only
    import paramiko

KEY = Path("secrets/lab_ed25519")
KNOWN_HOSTS = Path("secrets/known_hosts")
DEFAULT_TIMEOUT = 30.0
DEFAULT_CAP = 1024 * 1024


class HostKeyUnknown(guard.Refused):
    """No key is pinned for this machine: `seiaic-techlab ssh trust <machine>` first."""


class HostKeyChanged(guard.Refused):
    """The machine's key differs from the pinned one: refused, always."""


class CommandTimeout(guard.Refused):
    """The command ran past its timeout and was stopped."""


@dataclass(frozen=True)
class Target:
    """Where a machine answers: its address and port, and the machine to jump through."""

    host: str
    port: int = 22
    jump: str | None = None
    user: str = "root"


@dataclass(frozen=True)
class Result:
    exit_status: int
    stdout: bytes
    stderr: bytes
    truncated: bool


BASTION = "10.77.0.10"


def targets(root: Path) -> dict[str, Target]:
    """The lab's machines, from its settings (the gateway's address is LAB_WAN_IP)."""
    gateway = config.get(root, "LAB_WAN_IP", "192.168.150.2")
    services = config.get(root, "LAB_SERVICES_IP", "10.88.0.20")
    return {
        # on virbr-ctl, which only the host and the bastion share; its key pinned before it
        # boots (task lab:secrets), as lab-services' is
        "bastion": Target(BASTION, user="lab"),
        "gateway": Target(gateway),
        "client": Target("10.88.0.50", jump="bastion"),
        "services": Target(services, jump="bastion", user="lab"),
    }


def _known_name(target: Target) -> str:
    return target.host if target.port == 22 else f"[{target.host}]:{target.port}"


def fingerprint(key: paramiko.PKey) -> str:
    """The key's SHA256 fingerprint, as OpenSSH prints it."""
    digest = hashlib.sha256(key.asbytes()).digest()
    return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")


def _host_keys(root: Path) -> paramiko.HostKeys:
    import paramiko

    keys = paramiko.HostKeys()
    path = root / KNOWN_HOSTS
    if path.is_file():
        keys.load(str(path))
    return keys


def _save_host_keys(root: Path, keys: paramiko.HostKeys) -> None:
    path = root / KNOWN_HOSTS
    path.parent.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.close(fd)
    keys.save(str(path))
    path.chmod(0o600)


def _pkey(root: Path) -> paramiko.PKey:
    import paramiko

    path = root / KEY
    if not path.is_file():
        raise guard.Refused(f"missing {KEY}: task lab:secrets")
    return paramiko.Ed25519Key.from_private_key_file(str(path))


def _socket_to(root: Path, machines: dict[str, Target], target: Target, timeout: float, opened: list):
    """A socket (or a jump channel) to the target's SSH port."""
    if target.jump is None:
        return socket.create_connection((target.host, target.port), timeout=timeout)
    if target.jump not in machines or machines[target.jump].jump is not None:
        raise guard.Refused(f"jump {target.jump!r}: one level of jump, through a known machine")
    hop = connect(root, target.jump, machines=machines, timeout=timeout)
    opened.append(hop)
    return hop.get_transport().open_channel("direct-tcpip", (target.host, target.port), ("127.0.0.1", 0), timeout=timeout)


def connect(root: Path, machine: str, machines: dict[str, Target] | None = None, timeout: float = 10.0) -> paramiko.SSHClient:
    """An SSH client logged into `machine`, its host key checked against the pinned one."""
    import paramiko

    machines = machines if machines is not None else targets(root)
    guard.name(machine, "machine")
    if machine not in machines:
        raise guard.Refused(f"no machine {machine!r} ({', '.join(sorted(machines))})")
    target = machines[machine]
    key = _pkey(root)
    opened: list = []
    client = paramiko.SSHClient()
    client._setternet_hops = opened  # closed with the client by close()
    pinned = _host_keys(root)
    for name, entry in pinned.items():
        for kind, value in entry.items():
            client.get_host_keys().add(name, kind, value)
    client.set_missing_host_key_policy(paramiko.RejectPolicy())
    sock = _socket_to(root, machines, target, timeout, opened)
    try:
        client.connect(
            target.host,
            port=target.port,
            username=target.user,
            pkey=key,
            sock=sock,
            timeout=timeout,
            banner_timeout=timeout,
            auth_timeout=timeout,
            allow_agent=False,
            look_for_keys=False,
        )
    except paramiko.BadHostKeyException as error:
        close(client)
        raise HostKeyChanged(
            f"{machine}: its host key changed ({fingerprint(error.key)}); after a new image: "
            f"seiaic-techlab ssh forget {machine} && seiaic-techlab ssh trust {machine}"
        ) from None
    except paramiko.SSHException as error:
        close(client)
        if "not found in known_hosts" in str(error):
            raise HostKeyUnknown(f"{machine}: no host key pinned; seiaic-techlab ssh trust {machine}") from None
        raise
    return client


def close(client: paramiko.SSHClient) -> None:
    client.close()
    for hop in reversed(getattr(client, "_setternet_hops", [])):
        close(hop)


def run(
    root: Path,
    machine: str,
    args: list[str],
    machines: dict[str, Target] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    cap: int = DEFAULT_CAP,
) -> Result:
    """`args` on `machine`, quoted; stopped at `timeout` seconds, output cut at `cap` bytes."""
    command = guard.remote_command(args)
    client = connect(root, machine, machines=machines, timeout=min(timeout, 10.0))
    try:
        channel = client.get_transport().open_session(timeout=timeout)
        channel.settimeout(0.2)
        # the only command line sent to a remote shell: built by guard.remote_command above,
        # every argument quoted (red team: tests/redteam/test_remote_redteam.py)
        channel.exec_command(command)  # nosec B601
        out, err, truncated = bytearray(), bytearray(), False
        deadline = time.monotonic() + timeout
        while True:
            if time.monotonic() > deadline:
                channel.close()
                raise CommandTimeout(f"{machine}: stopped after {timeout:g} s")
            got = False
            for ready, read, buf in ((channel.recv_ready, channel.recv, out), (channel.recv_stderr_ready, channel.recv_stderr, err)):
                if ready():
                    data = read(65536)
                    got = got or bool(data)
                    room = cap - len(out) - len(err)
                    buf += data[: max(room, 0)]
                    if len(data) > room:
                        truncated = True
            if truncated:
                channel.close()
                return Result(-1, bytes(out), bytes(err), True)
            if not got and channel.exit_status_ready() and not channel.recv_ready() and not channel.recv_stderr_ready():
                return Result(channel.recv_exit_status(), bytes(out), bytes(err), False)
            if not got:
                time.sleep(0.02)
    finally:
        close(client)


def scan_key(root: Path, machine: str, machines: dict[str, Target] | None = None, timeout: float = 10.0) -> paramiko.PKey:
    """The host key the machine offers now, without logging in."""
    import paramiko

    machines = machines if machines is not None else targets(root)
    guard.name(machine, "machine")
    if machine not in machines:
        raise guard.Refused(f"no machine {machine!r}")
    target = machines[machine]
    opened: list = []
    sock = _socket_to(root, machines, target, timeout, opened)
    transport = paramiko.Transport(sock)
    try:
        transport.start_client(timeout=timeout)
        return transport.get_remote_server_key()
    finally:
        transport.close()
        for hop in reversed(opened):
            close(hop)


def trust(root: Path, machine: str, machines: dict[str, Target] | None = None) -> tuple[str, bool]:
    """Pin the machine's current host key; (fingerprint, newly pinned). A different key
    already pinned is refused: forget it first, knowingly."""
    machines = machines if machines is not None else targets(root)
    key = scan_key(root, machine, machines)
    keys = _host_keys(root)
    name = _known_name(machines[machine])
    pinned = keys.lookup(name)
    if pinned and key.get_name() in pinned:
        if pinned[key.get_name()] != key:
            raise HostKeyChanged(f"{machine}: a different key is pinned; seiaic-techlab ssh forget {machine} first")
        return fingerprint(key), False
    keys.add(name, key.get_name(), key)
    _save_host_keys(root, keys)
    return fingerprint(key), True


def forget(root: Path, machine: str, machines: dict[str, Target] | None = None) -> bool:
    machines = machines if machines is not None else targets(root)
    guard.name(machine, "machine")
    if machine not in machines:
        raise guard.Refused(f"no machine {machine!r}")
    keys = _host_keys(root)
    name = _known_name(machines[machine])
    if name not in keys:
        return False
    del keys[name]
    _save_host_keys(root, keys)
    return True


def pinned(root: Path, machine: str, machines: dict[str, Target] | None = None) -> list[str]:
    machines = machines if machines is not None else targets(root)
    entry = _host_keys(root).lookup(_known_name(machines[machine])) or {}
    return [f"{kind} {fingerprint(key)}" for kind, key in entry.items()]
