"""Shared fixtures. Tests stay offline: the SSH server below runs inside the test process,
on 127.0.0.1, so remote commands are tried for real without a lab.

The fake machine does not run commands. It answers by the first word of what it receives:

  echo ...   sends back the exact command line it received (so a test sees the quoting)
  fail       writes to stderr and exits 7
  sleep      never answers (the client's timeout must stop it)
  flood      sends 3 MiB (the client's cap must cut it)
"""

from __future__ import annotations

import io
import shlex
import socket
import threading
from pathlib import Path

import pytest


def _ed25519():
    import paramiko
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    pem = ed25519.Ed25519PrivateKey.generate().private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.OpenSSH, serialization.NoEncryption()
    )
    return pem, paramiko.Ed25519Key.from_private_key(io.StringIO(pem.decode()))


class FakeMachine:
    """An SSH server on 127.0.0.1 with its own host key, accepting one client key."""

    def __init__(self, client_key, host_key=None):
        import paramiko

        self.client_key = client_key
        self.host_key = host_key or _ed25519()[1]
        self.commands: list[str] = []
        self.password_attempts = 0
        self.forwards: list[tuple[str, int]] = []
        self.pending: dict[int, tuple[str, int]] = {}
        self.listener = socket.socket()
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(8)
        self.port = self.listener.getsockname()[1]
        self.paramiko = paramiko
        self.alive = True
        threading.Thread(target=self._serve, daemon=True).start()

    def close(self):
        self.alive = False
        self.listener.close()

    def _serve(self):
        while self.alive:
            try:
                sock, _ = self.listener.accept()
            except OSError:
                return
            threading.Thread(target=self._session, args=(sock,), daemon=True).start()

    def _session(self, sock):
        paramiko = self.paramiko
        machine = self

        class Interface(paramiko.ServerInterface):
            def get_allowed_auths(self, username):
                return "publickey"

            def check_auth_password(self, username, password):
                machine.password_attempts += 1
                return paramiko.AUTH_FAILED

            def check_auth_publickey(self, username, key):
                ok = username == "root" and key == machine.client_key
                return paramiko.AUTH_SUCCESSFUL if ok else paramiko.AUTH_FAILED

            def check_channel_request(self, kind, chanid):
                return paramiko.OPEN_SUCCEEDED if kind == "session" else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

            def check_channel_direct_tcpip_request(self, chanid, origin, destination):
                machine.forwards.append(destination)
                machine.pending[chanid] = destination
                return paramiko.OPEN_SUCCEEDED

            def check_channel_exec_request(self, channel, command):
                text = command.decode()
                machine.commands.append(text)
                threading.Thread(target=machine._answer, args=(channel, text), daemon=True).start()
                return True

        transport = paramiko.Transport(sock)
        transport.add_server_key(self.host_key)
        try:
            transport.start_server(server=Interface())
        except Exception:
            return
        while transport.is_active():
            channel = transport.accept(1)
            if channel is None:
                continue
            dest = self.pending.pop(channel.get_id(), None)
            if dest is not None:  # a direct-tcpip channel: the jump to the next machine
                threading.Thread(target=self._pipe, args=(channel, dest), daemon=True).start()

    def _pipe(self, channel, dest):
        upstream = socket.create_connection(dest)

        def one_way(read, write):
            try:
                while True:
                    data = read(65536)
                    if not data:
                        break
                    write(data)
            except (OSError, EOFError):
                pass
            finally:
                for end in (channel, upstream):
                    try:
                        end.close()
                    except (OSError, EOFError):  # the other side closed it first
                        pass

        threading.Thread(target=one_way, args=(channel.recv, upstream.sendall), daemon=True).start()
        one_way(upstream.recv, channel.sendall)

    def _answer(self, channel, text):
        # paramiko replies to the exec request only after check_channel_exec_request returns;
        # answering at once could close the channel before that reply is sent
        import time

        time.sleep(0.05)
        first = shlex.split(text)[0] if text.strip() else ""
        try:
            if first == "echo":
                channel.sendall(text.encode())
                channel.send_exit_status(0)
            elif first == "fail":
                channel.sendall_stderr(b"it failed\n")
                channel.send_exit_status(7)
            elif first == "sleep":
                return
            elif first == "flood":
                block = b"x" * 65536
                for _ in range(48):
                    channel.sendall(block)
                channel.send_exit_status(0)
            else:
                channel.send_exit_status(127)
            channel.close()
        except (OSError, EOFError):  # the client went away first (cap, timeout)
            pass


@pytest.fixture(autouse=True)
def no_lab_settings_from_the_shell(monkeypatch):
    """Tests read their own settings files only. Under `task`, the root Taskfile loads .env
    and .env.example into the environment, and the shell wins over files by design; left
    there, those values would leak into every test (met in #57: an empty LAB_AI_MODEL)."""
    import os

    for name in list(os.environ):
        if name.startswith(("LAB_", "OPENWRT_")):
            monkeypatch.delenv(name)


@pytest.fixture
def ssh_lab(tmp_path):
    """A repository root with the lab's key, and two fake machines: a gateway, and a client
    reached only through the gateway (as on virbr-lab)."""
    pytest.importorskip("paramiko")
    from seiaic_techlab import remote

    pem, key = _ed25519()
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github" / "bos.json").write_text("{}")
    secrets = tmp_path / "secrets"
    secrets.mkdir(mode=0o700)
    (secrets / "lab_ed25519").write_bytes(pem)
    public = key  # the server accepts the key's public half
    gateway, client = FakeMachine(public), FakeMachine(public)
    machines = {
        "gateway": remote.Target("127.0.0.1", gateway.port),
        "client": remote.Target("127.0.0.1", client.port, jump="gateway"),
    }

    class Lab:
        root = Path(tmp_path)

    lab = Lab()
    lab.machines, lab.gateway, lab.client, lab.key = machines, gateway, client, key
    yield lab
    gateway.close()
    client.close()
