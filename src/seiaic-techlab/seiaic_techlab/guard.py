"""The blue team's shared checks (OpenSpec change add-blue-team-checks).

Every part of seiaic-techlab that takes input from outside - a command-line argument, an
HTTP request, an MCP tool call, a setting, a model's answer - passes it through one of these
before it is used. Deny by default, allow by list. Each check raises `Refused` with a reason
that names the rule, never the secret.

The red-team samples in tests/redteam/ throw a corpus of hostile inputs at each check.

For your future self: keep these small and boring. A check that needs a long comment to be
understood is a check that will be bypassed; split it instead.
"""

from __future__ import annotations

import ipaddress
import re
import shlex
import socket
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from urllib.parse import urlsplit


class Refused(ValueError):
    """An input broke a rule of the blue team. The message says which rule."""


# --- names ----------------------------------------------------------------------------

NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{0,62}")


def name(value: str, kind: str = "name") -> str:
    """A name of a thing (container, machine, image part): lowercase letters, digits, and
    `_ . -` after the first character, at most 63 characters. Never starts with `-`, so it
    can never be read as an option."""
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise Refused(f"{kind} {value!r:.80}: only [a-z0-9][a-z0-9_.-]{{0,62}}")
    return value


# --- text -----------------------------------------------------------------------------


def no_control(value: str, kind: str = "value") -> str:
    """Text without NUL, CR, LF or other control characters (header and log injection)."""
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise Refused(f"{kind}: control characters are not allowed")
    return value


def bounded(value: str | bytes, limit: int, kind: str = "value") -> str | bytes:
    """A value no longer than `limit` (characters or bytes)."""
    if len(value) > limit:
        raise Refused(f"{kind}: longer than {limit}")
    return value


# --- commands -------------------------------------------------------------------------


def argv(args: Iterable[str]) -> list[str]:
    """A command as a list of arguments: never empty, each a string without NUL."""
    out = list(args)
    if not out:
        raise Refused("command: empty")
    for arg in out:
        if not isinstance(arg, str) or "\x00" in arg:
            raise Refused("command: every argument is a string without NUL")
    return out


def remote_command(args: Iterable[str]) -> str:
    """A command for a remote POSIX shell (SSH, ADB): each argument quoted, so no argument
    can end the command and start another."""
    return shlex.join(argv(args))


# --- paths ----------------------------------------------------------------------------


def below(root: Path, candidate: str | Path) -> Path:
    """`candidate` resolved (`..` and symbolic links followed) and inside `root`."""
    text = str(candidate)
    if "\x00" in text:
        raise Refused("path: NUL is not allowed")
    base = Path(root).resolve()
    path = (base / text).resolve() if not Path(text).is_absolute() else Path(text).resolve()
    if not path.is_relative_to(base):
        raise Refused(f"path {text!r:.80}: outside {base}")
    return path


# --- addresses and URLs ---------------------------------------------------------------

# never called, whatever a name resolves to: cloud metadata, link-local, "this network"
_NEVER = [ipaddress.ip_network(n) for n in ("169.254.0.0/16", "fe80::/10", "0.0.0.0/8", "fd00:ec2::254/128", "100.100.100.200/32")]

Resolver = Callable[[str], list[str]]


def _resolve(host: str) -> list[str]:
    return sorted({info[4][0] for info in socket.getaddrinfo(host, None)})


def _address(text: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    ip = ipaddress.ip_address(text.split("%", 1)[0])
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip


def never_called(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return ip.is_multicast or ip.is_unspecified or ip.is_reserved or any(ip in net for net in _NEVER)


def private_address(host: str, resolve: Resolver = _resolve) -> list[str]:
    """`host`'s addresses, each loopback or private (RFC 1918, ULA), never link-local."""
    addresses = resolve(host)
    if not addresses:
        raise Refused(f"host {host!r:.80}: no address")
    for text in addresses:
        ip = _address(text)
        if never_called(ip) or not (ip.is_loopback or ip.is_private):
            raise Refused(f"host {host!r:.80}: {ip} is not a private or loopback address")
    return addresses


def host_allowed(host: str, allowed: Iterable[str]) -> bool:
    """`host` is one of `allowed`, or under one written as `*.suffix`."""
    host = host.lower().rstrip(".")
    for pattern in allowed:
        pattern = pattern.strip().lower().rstrip(".")
        if not pattern:
            continue
        if pattern.startswith("*."):
            if host.endswith(pattern[1:]) and host != pattern[2:]:
                return True
        elif host == pattern:
            return True
    return False


def url(
    value: str,
    allowed_hosts: Iterable[str],
    schemes: Iterable[str] = ("http", "https"),
    resolve: Resolver | None = _resolve,
) -> str:
    """A URL to an allowed host, with an allowed scheme, no user or password in it, and -
    when `resolve` is given - no address of the host among those never called."""
    no_control(value, "URL")
    parts = urlsplit(value)
    if parts.scheme not in set(schemes):
        raise Refused(f"URL: scheme {parts.scheme!r} not allowed")
    if parts.username is not None or parts.password is not None or "@" in parts.netloc:
        raise Refused("URL: no user or password in a URL")
    host = parts.hostname or ""
    if not host or not host_allowed(host, allowed_hosts):
        raise Refused(f"URL: host {host!r:.80} not allowed")
    try:
        parts.port  # noqa: B018 - raises on a bad port
    except ValueError as error:
        raise Refused("URL: bad port") from error
    if resolve is not None:
        for text in resolve(host):
            if never_called(_address(text)):
                raise Refused(f"URL: {host} resolves to {text}, never called")
    return value


# --- secrets --------------------------------------------------------------------------

SECRET_KEY = re.compile(r"PASSWORD|PASSWD|TOKEN|SECRET|KEY|CREDENTIAL|AUTH", re.I)


def public(settings: Mapping[str, object]) -> dict[str, object]:
    """Settings without any whose name looks like it holds a secret (public keys included:
    leaving out too much is cheaper than leaking one)."""
    return {k: v for k, v in settings.items() if not SECRET_KEY.search(k)}


def loopback_bind(host: str) -> str:
    """An address a server of the lab may listen on: the loopback only."""
    if host not in ("127.0.0.1", "::1", "localhost"):
        raise Refused(f"listen address {host!r:.80}: only 127.0.0.1 or ::1")
    return host
