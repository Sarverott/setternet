"""Containers through Podman (OpenSpec change add-lab-containers).

A container must never own its host. So a run is described by a small, closed set of fields
(`RunSpec`); everything else is refused by name, and the argument list is built here, never
taken from the caller:

- names checked by `guard.name`; images only from allowed registries, with a tag or digest;
- no privileged mode, host network, PID, IPC or user namespaces, added capabilities, devices
  or security options: asked for, they are refused with their name;
- every container runs with `--cap-drop=ALL`, `--security-opt=no-new-privileges` and a PID
  limit; its root filesystem is read-only unless the spec says otherwise;
- a mount's host side resolves below the data directory (`LAB_CONTAINER_DATA`), a published
  port names a loopback or private host address.

The engine is `podman` (LAB_CONTAINER_ENGINE); `docker` takes the same arguments and lets the
commands be tried on a host without Podman. The commands run here (subprocess, argument
list) or on a lab machine through remote commands.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from . import config, guard

ENGINES = ("podman", "docker")
DEFAULT_REGISTRIES = "docker.io/library,ghcr.io,quay.io"
IMAGE = re.compile(
    r"(?P<registry>[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:[0-9]{1,5})?)/(?P<path>[a-z0-9]+([._/-][a-z0-9]+)*)"
    r"(:(?P<tag>[A-Za-z0-9_][A-Za-z0-9_.-]{0,127})|@sha256:(?P<digest>[0-9a-f]{64}))"
)
ENV_KEY = re.compile(r"[A-Z_][A-Z0-9_]{0,63}")
CONTAINER_PATH = re.compile(r"/[A-Za-z0-9_.@/-]{0,255}")
REFUSED_OPTIONS = {
    "privileged", "network", "net", "pid", "ipc", "uts", "userns", "cap_add", "cap-add", "device", "devices",
    "security_opt", "security-opt", "volumes_from", "volumes-from", "cgroupns", "mount", "group_add", "sysctl",
}
ALLOWED_FIELDS = {"name", "image", "command", "env", "ports", "volumes", "read_only", "memory"}

Executor = Callable[[list[str]], subprocess.CompletedProcess]


def engine_of(root: Path) -> str:
    engine = config.get(root, "LAB_CONTAINER_ENGINE", "podman")
    if engine not in ENGINES:
        raise guard.Refused(f"LAB_CONTAINER_ENGINE={engine!r}: one of {', '.join(ENGINES)}")
    return engine


def image(value: str, registries: str = DEFAULT_REGISTRIES) -> str:
    """An image with its registry, from an allowed one, with a tag or a digest."""
    guard.bounded(value, 300, "image")
    match = IMAGE.fullmatch(value)
    if not match:
        raise guard.Refused(f"image {value!r:.80}: <registry>/<path>:<tag> or @sha256:<digest>")
    full = f"{match['registry']}/{match['path']}"
    allowed = [r.strip().rstrip("/") for r in registries.split(",") if r.strip()]
    if not any(full == r or full.startswith(r + "/") for r in allowed):
        raise guard.Refused(f"image {value!r:.80}: registry not in LAB_CONTAINER_REGISTRIES")
    return value


@dataclass
class RunSpec:
    """What may be asked of a container; nothing else can be."""

    name: str
    image: str
    command: list[str] = field(default_factory=list)
    env: dict[str, str] = field(default_factory=dict)
    ports: list[str] = field(default_factory=list)  # "<host ip>:<host port>:<container port>"
    volumes: list[str] = field(default_factory=list)  # "<path below data>:<container path>[:ro]"
    read_only: bool = True
    memory: str = "512m"

    @classmethod
    def from_request(cls, request: Mapping[str, object]) -> RunSpec:
        """A spec from outside (API, MCP, a file): refused options named, unknown fields refused."""
        asked = set(request)
        refused = sorted(asked & REFUSED_OPTIONS)
        if refused:
            raise guard.Refused(f"options never allowed: {', '.join(refused)}")
        unknown = sorted(asked - ALLOWED_FIELDS)
        if unknown:
            raise guard.Refused(f"unknown fields: {', '.join(unknown)}")
        return cls(**request)  # type: ignore[arg-type]


def _port(value: str) -> list[str]:
    parts = value.rsplit(":", 2)
    if len(parts) != 3 or not all(parts):
        raise guard.Refused(f"port {value!r:.40}: <host ip>:<host port>:<container port>")
    host, hport, cport = parts
    host = host.strip("[]")
    guard.private_address(host, resolve=lambda h: [h])
    for p in (hport, cport.removesuffix("/udp").removesuffix("/tcp")):
        if not p.isdigit() or not 1 <= int(p) <= 65535:
            raise guard.Refused(f"port {value!r:.40}: ports are 1-65535")
    if int(hport) < 1024:
        raise guard.Refused(f"port {value!r:.40}: host ports below 1024 are not published")
    return ["--publish", value]


def _volume(value: str, data: Path) -> list[str]:
    parts = value.split(":")
    if len(parts) not in (2, 3) or (len(parts) == 3 and parts[2] not in ("ro", "rw")):
        raise guard.Refused(f"volume {value!r:.60}: <path below data>:<container path>[:ro|rw]")
    host = guard.below(data, parts[0])
    if not CONTAINER_PATH.fullmatch(parts[1]) or ".." in parts[1].split("/"):
        raise guard.Refused(f"volume {value!r:.60}: the container path is absolute, plain")
    mode = parts[2] if len(parts) == 3 else "ro"
    return ["--volume", f"{host}:{parts[1]}:{mode}"]


def run_argv(spec: RunSpec, engine: str, data: Path, registries: str = DEFAULT_REGISTRIES) -> list[str]:
    """The engine's argument list for `spec`, every part checked."""
    if engine not in ENGINES:
        raise guard.Refused(f"engine {engine!r}")
    argv = [
        engine, "run", "--detach", "--name", guard.name(spec.name, "container name"),
        "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=512",
    ]
    if not re.fullmatch(r"[1-9][0-9]{0,5}[mg]", spec.memory):
        raise guard.Refused(f"memory {spec.memory!r:.20}: like 512m or 2g")
    argv += ["--memory", spec.memory]
    if spec.read_only:
        argv.append("--read-only")
    for key, value in spec.env.items():
        if not ENV_KEY.fullmatch(key):
            raise guard.Refused(f"environment name {key!r:.40}")
        guard.no_control(str(value), f"environment {key}")
        argv += ["--env", f"{key}={value}"]
    for port in spec.ports:
        argv += _port(port)
    for volume in spec.volumes:
        argv += _volume(volume, data)
    argv += ["--", image(spec.image, registries)]
    argv += guard.argv(spec.command) if spec.command else []
    return argv


def simple_argv(engine: str, action: str, name: str) -> list[str]:
    if action not in ("stop", "rm", "inspect", "logs"):
        raise guard.Refused(f"action {action!r}")
    return [engine, action, "--", guard.name(name, "container name")]


def ps_argv(engine: str) -> list[str]:
    return [engine, "ps", "--all", "--format", "{{json .}}"]


def parse_ps(text: str) -> list[dict[str, str]]:
    """`ps --format '{{json .}}'` of podman or docker, as name, image, state."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        items = item if isinstance(item, list) else [item]
        for row in items:
            names = row.get("Names")
            name = names[0] if isinstance(names, list) and names else str(names or "")
            rows.append({"name": name, "image": str(row.get("Image", "")), "state": str(row.get("State", ""))})
    return rows


def local_executor(argv: list[str]) -> subprocess.CompletedProcess:
    program = shutil.which(argv[0])
    if not program:
        raise guard.Refused(f"{argv[0]} is not installed here (LAB_CONTAINER_ENGINE, or --on <machine>)")
    return subprocess.run([program, *argv[1:]], capture_output=True, text=True, timeout=120, check=False)


def remote_executor(root: Path, machine: str) -> Executor:
    from . import remote

    def run(argv: list[str]) -> subprocess.CompletedProcess:
        result = remote.run(root, machine, argv, timeout=120)
        return subprocess.CompletedProcess(argv, result.exit_status, result.stdout.decode(errors="replace"), result.stderr.decode(errors="replace"))

    return run


def settings(root: Path) -> tuple[str, Path, str]:
    engine = engine_of(root)
    data = root / config.get(root, "LAB_CONTAINER_DATA", "data/containers")
    registries = config.get(root, "LAB_CONTAINER_REGISTRIES", DEFAULT_REGISTRIES)
    return engine, data, registries
