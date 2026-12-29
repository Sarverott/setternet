"""The files the image builders bake in, from the lab's settings, every value checked.

Three builders use it: OpenWrt (the gateway, the client), Debian (the services VM) and
Alpine (the bastion).

## OpenWrt

OpenWrt has no cloud-init: what a machine is on its first boot is baked into its image by
the Image Builder (scripts/builders/openwrt/build.sh). The image gets four files:

    /etc/uci-defaults/99-setternet   first-boot.sh: the same for every role, holds no value
    /etc/setternet/config.uci        the role's settings as a uci batch (<role>/config.uci,
                                     its @NAME@ placeholders filled here with checked values)
    /etc/setternet/root.hash         root's password hash (console modes password and bastion)
    /etc/dropbear/authorized_keys    the lab's SSH key

Why not a shell script with the values pasted in (the first way, #80): a setting such as
LAB_WG_DNS="1.1.1.1'; reboot; '" would have run as root on the gateway's first boot. Here
every value must match a strict form (an address, a network, a port, a key) before it is
written, nothing is written into a script, and a value that does not fit stops the build.

## Debian (the services VM)

The image is baked without any setting (scripts/builders/debian/customize.txt); what is
particular to the machine comes with cloud-init's NoCloud seed (scripts/builders/debian/seed/):
its address, the lab's key, its own host key. `seed` fills those templates, each value
checked and written as a JSON string, which is a quoted YAML scalar: a value cannot add a
key or a line. `debian_source` checks where the base image comes from and its SHA-512.

## Alpine (the bastion)

As for Debian: the image is baked without any setting (scripts/builders/alpine/customize.txt),
the seed (scripts/builders/alpine/seed/) brings the lab's key, the bastion's host key and its
NTP upstream, each checked (BASTION_CHECKS). Its addresses are the lab's own, not settings.

For your future self: add a placeholder by adding its check to CHECKS (or SEED_CHECKS) and
its value to `values` (or `seed`); a placeholder without a check is refused, so none slips through.
"""

from __future__ import annotations

import base64
import binascii
import ipaddress
import os
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

import json

from . import config, console
from .guard import Refused

ROLES = ("gateway", "client")
BUILDER = Path("scripts/builders/openwrt")
PLACEHOLDER = re.compile(r"@([A-Z][A-Z0-9_]*)@")
# characters that could end a uci value or start a new line: no checked value holds them
UNSAFE = re.compile(r"['\"\\\n\r\x00`$]")


# --- the checks: each takes a setting's text and returns it, or raises Refused -----------


def ipv4(value: str, kind: str = "IPv4 address") -> str:
    try:
        address = ipaddress.IPv4Address(value)
    except ValueError:
        raise Refused(f"{kind}: not an IPv4 address") from None
    if str(address) != value:
        raise Refused(f"{kind}: not in its plain form")
    return value


def interface(value: str, kind: str = "address with prefix") -> str:
    """An address with its prefix, e.g. 10.200.0.2/24 (IPv4 or IPv6)."""
    try:
        ipaddress.ip_interface(value)
    except ValueError:
        raise Refused(f"{kind}: not an address with a prefix") from None
    if "/" not in value:
        raise Refused(f"{kind}: the prefix is missing")
    return value


def network(value: str, kind: str = "network") -> str:
    """A network, e.g. 10.200.0.0/24 or 0.0.0.0/0 (host bits must be zero)."""
    try:
        ipaddress.ip_network(value, strict=True)
    except ValueError:
        raise Refused(f"{kind}: not a network") from None
    if "/" not in value:
        raise Refused(f"{kind}: the prefix is missing")
    return value


def networks(value: str, kind: str = "networks") -> str:
    """Networks separated by commas; spaces around them are allowed."""
    parts = [part.strip() for part in value.split(",")]
    if not value.strip() or not all(parts):
        raise Refused(f"{kind}: an empty entry")
    return ",".join(network(part, kind) for part in parts)


HOSTNAME = re.compile(r"(?=.{1,253}$)[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)*", re.I)


def host(value: str, kind: str = "host") -> str:
    """An IP address (IPv4 or IPv6) or a DNS name."""
    try:
        ipaddress.ip_address(value)
        return value
    except ValueError:
        pass
    if not HOSTNAME.fullmatch(value):
        raise Refused(f"{kind}: neither an address nor a DNS name")
    return value


def port(value: str, kind: str = "port") -> str:
    if not value.isascii() or not value.isdigit() or not 1 <= int(value) <= 65535 or value != str(int(value)):
        raise Refused(f"{kind}: not a port (1-65535)")
    return value


def wireguard_key(value: str, kind: str = "WireGuard key") -> str:
    """A WireGuard key: 32 bytes in base64 (44 characters, ending in =)."""
    if not re.fullmatch(r"[A-Za-z0-9+/]{43}=", value):
        raise Refused(f"{kind}: not 44 characters of base64")
    try:
        raw = base64.b64decode(value, validate=True)
    except binascii.Error:
        raise Refused(f"{kind}: not base64") from None
    if len(raw) != 32:
        raise Refused(f"{kind}: not 32 bytes")
    return value


def ssh_public_key(value: str, kind: str = "SSH public key") -> str:
    """One ed25519 public key line: type, key, an optional comment; no options."""
    match = re.fullmatch(r"ssh-ed25519 ([A-Za-z0-9+/]+={0,2})( [ -~]{0,100})?", value)
    if not match:
        raise Refused(f"{kind}: not one ssh-ed25519 key line")
    try:
        base64.b64decode(match.group(1), validate=True)
    except binascii.Error:
        raise Refused(f"{kind}: not base64") from None
    return value


def shadow_hash(value: str, kind: str = "password hash") -> str:
    """A SHA-512 crypt hash as `openssl passwd -6` makes it."""
    if not re.fullmatch(r"\$6\$[./0-9A-Za-z]{1,16}\$[./0-9A-Za-z]{86}", value):
        raise Refused(f"{kind}: not a SHA-512 crypt hash")
    return value


def endpoint(value: str) -> tuple[str, str]:
    """host:port, or [IPv6]:port; returns (host, port), both checked."""
    match = re.fullmatch(r"\[([0-9A-Fa-f:.]+)\]:(\d+)", value) or re.fullmatch(r"([^:\[\]]+):(\d+)", value)
    if not match:
        raise Refused("LAB_WG_ENDPOINT: not host:port")
    return host(match.group(1), "LAB_WG_ENDPOINT"), port(match.group(2), "LAB_WG_ENDPOINT")


# every placeholder a template may hold, with its check
CHECKS: dict[str, Callable[[str], str]] = {
    "WAN_IP": lambda v: ipv4(v, "LAB_WAN_IP"),
    "WAN_GATEWAY": lambda v: ipv4(v, "LAB_WAN_GATEWAY"),
    "WG_ADDRESS": lambda v: interface(v, "LAB_WG_ADDRESS"),
    "WG_ENDPOINT_HOST": lambda v: host(v, "LAB_WG_ENDPOINT"),
    "WG_ENDPOINT_PORT": lambda v: port(v, "LAB_WG_ENDPOINT"),
    "WG_PRIVATE_KEY": lambda v: wireguard_key(v, "secrets/wg-gateway.key"),
    "WG_PEER_PUBLIC_KEY": lambda v: wireguard_key(v, "the upstream's public key"),
    "SERVICES_IP": lambda v: lab_address(v, "LAB_SERVICES_IP"),
}


# --- the templates -------------------------------------------------------------------


def render(template: str, values: Mapping[str, str]) -> str:
    """The template with every @NAME@ replaced by its checked value.

    Comment lines (#) and blank lines are dropped, so templates can explain themselves
    without relying on uci's parser to skip comments. Every placeholder must have a check
    and a value; a value that fails its check, or holds a quote, a backslash, a dollar, a
    backtick or a line break, stops the render.
    """
    lines = [line for line in template.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    text = "\n".join(lines)
    for name in sorted(set(PLACEHOLDER.findall(text))):
        if name not in CHECKS:
            raise Refused(f"@{name}@: no check for this placeholder")
        if name not in values:
            raise Refused(f"@{name}@: no value")
        value = CHECKS[name](values[name])
        if UNSAFE.search(value):
            raise Refused(f"@{name}@: a character that could end the value")
        text = text.replace(f"@{name}@", value)
    return text + "\n"


def uci_line(command: str, option: str, value: str) -> str:
    """One uci batch line from parts that were checked already; refuses anything unsafe."""
    if UNSAFE.search(value) or not re.fullmatch(r"[A-Za-z0-9_.@\[\]-]+", option):
        raise Refused(f"{option}: unsafe uci line")
    return f"{command} {option}='{value}'"


# --- the files of one role -------------------------------------------------------------


@dataclass(frozen=True)
class File:
    path: str  # where it goes in the image
    text: str
    mode: int


def _secret(root: Path, name: str) -> str:
    path = root / "secrets" / name
    if not path.is_file() or not path.stat().st_size:
        raise Refused(f"missing secrets/{name}: task lab:secrets")
    return path.read_text().strip()


def values(root: Path, role: str, settings: Mapping[str, str]) -> dict[str, str]:
    """The placeholders' values of a role, from the settings and secrets/ (unchecked yet)."""
    found: dict[str, str] = {}
    if role == "gateway":
        found["WAN_IP"] = settings.get("LAB_WAN_IP", "192.168.150.2")
        found["WAN_GATEWAY"] = settings.get("LAB_WAN_GATEWAY", "192.168.150.1")
        found["WG_ADDRESS"] = settings.get("LAB_WG_ADDRESS", "10.200.0.2/24")
        found["WG_ENDPOINT_HOST"], found["WG_ENDPOINT_PORT"] = endpoint(
            settings.get("LAB_WG_ENDPOINT", "192.168.150.1:51820"))
        found["WG_PRIVATE_KEY"] = _secret(root, "wg-gateway.key")
        found["WG_PEER_PUBLIC_KEY"] = settings.get("LAB_WG_PEER_PUBLIC_KEY") or _secret(root, "wg-peer.pub")
        found["SERVICES_IP"] = settings.get("LAB_SERVICES_IP", "10.88.0.20")
    return found


def extra_lines(role: str, settings: Mapping[str, str], mode: str) -> list[str]:
    """The uci lines that depend on lists or options, so a template cannot hold them."""
    lines: list[str] = []
    if role == "gateway":
        # the peer's allowed networks, one list entry each (comma-separated in the settings)
        allowed = networks(settings.get("LAB_WG_ALLOWED_IPS", "10.200.0.0/24"), "LAB_WG_ALLOWED_IPS")
        for net in allowed.split(","):
            lines.append(uci_line("add_list", "network.@wireguard_wg0[-1].allowed_ips", net))
        # the upstream's DNS, when given: then the lab's names are asked through the tunnel only
        dns = settings.get("LAB_WG_DNS", "").strip()
        if dns:
            try:
                ipaddress.ip_address(dns)
            except ValueError:
                raise Refused("LAB_WG_DNS: not an IP address") from None
            lines.append(uci_line("set", "dhcp.@dnsmasq[0].noresolv", "1"))
            lines.append(uci_line("add_list", "dhcp.@dnsmasq[0].server", dns))
    if console.mode_of(mode) in console.WITH_PASSWORD:
        # the serial console asks for root's password (its hash goes in root.hash)
        lines.append(uci_line("set", "system.@system[0].ttylogin", "1"))
    return lines


def files(root: Path, role: str, environ: Mapping[str, str] | None = None,
          digest: str | None = None) -> list[File]:
    """Every file of a role's first boot, rendered and checked; nothing is written here."""
    if role not in ROLES:
        raise Refused(f"no role {role!r} ({', '.join(ROLES)})")
    environ = os.environ if environ is None else environ
    settings = {key: value for key, (value, _) in config.load(root, environ).items()}
    # a lab setting given only in the shell counts too, even when .env.example lacks it
    settings |= {key: environ[key] for key in environ if key.startswith(("LAB_", "OPENWRT_"))}
    mode = console.mode_of(settings.get("LAB_CONSOLE_MODE"))
    builder = root / BUILDER
    batch = render((builder / role / "config.uci").read_text(), values(root, role, settings))
    batch += "".join(line + "\n" for line in extra_lines(role, settings, mode))
    out = [
        File("etc/uci-defaults/99-setternet", (builder / "first-boot.sh").read_text(), 0o644),
        File("etc/setternet/config.uci", batch, 0o600),
        File("etc/dropbear/authorized_keys", ssh_public_key(_secret(root, "lab_ed25519.pub")) + "\n", 0o600),
    ]
    if mode in console.WITH_PASSWORD:
        if digest is None:
            raise Refused(f"console mode {mode}: the password's hash is needed")
        out.append(File("etc/setternet/root.hash", shadow_hash(digest) + "\n", 0o600))
    return out


def write(files_: list[File], into: Path) -> list[Path]:
    """The files under `into` (the Image Builder's files/ directory) with their modes.

    Directories are 0755: the Image Builder copies modes into the image, and OpenWrt's /etc
    must stay readable (with 0700 ubusd cannot read it and the boot stops at "procd: - ubus -").
    The files holding keys are 0600 there; on this host `into` itself is private (mktemp -d).
    """
    written = []
    for file in files_:
        path = into / file.path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(file.text)
        os.chmod(path, file.mode)
        written.append(path)
    for directory in [into, *[p for p in into.rglob("*") if p.is_dir()]]:
        # directories only, inside the private build directory; 0755 is what the image needs
        # (almanac case ubus-etc-0700); the files holding keys stay 0600
        os.chmod(directory, 0o755)  # nosec B103
    return written


# --- Debian: the services VM ---------------------------------------------------------

DEBIAN = Path("scripts/builders/debian")
LAB_NETWORK = ipaddress.IPv4Network("10.88.0.0/24")
# addresses of virbr-lab that belong to someone else: the gateway, the bastion, the client
TAKEN = {"10.88.0.1": "lab-gateway", "10.88.0.10": "lab-bastion", "10.88.0.50": "lab-client"}


def lab_address(value: str, kind: str = "LAB_SERVICES_IP") -> str:
    """An address of virbr-lab for a machine: inside 10.88.0.0/24, not the network's own, not taken."""
    address = ipaddress.IPv4Address(ipv4(value, kind))
    if address not in LAB_NETWORK or address in (LAB_NETWORK.network_address, LAB_NETWORK.broadcast_address):
        raise Refused(f"{kind}: not a machine's address in {LAB_NETWORK}")
    if value in TAKEN:
        raise Refused(f"{kind}: {value} is {TAKEN[value]}'s")
    if 100 <= int(address) - int(LAB_NETWORK.network_address) <= 199:
        raise Refused(f"{kind}: inside the gateway's DHCP range (.100-.199)")
    return value


# the armour of an OpenSSH private key, assembled so that no scanner takes this file for a key
ARMOUR = " ".join(("OPENSSH", "PRIVATE", "KEY"))
BEGIN, END = f"-----BEGIN {ARMOUR}-----", f"-----END {ARMOUR}-----"


def openssh_private_key(value: str, kind: str = "SSH private key") -> str:
    """An unencrypted OpenSSH private key: its armour and base64 lines, nothing else."""
    lines = value.strip().splitlines()
    if (len(lines) < 3 or lines[0] != BEGIN
            or lines[-1] != END
            or not all(re.fullmatch(r"[A-Za-z0-9+/=]{1,76}", line) for line in lines[1:-1])):
        raise Refused(f"{kind}: not an OpenSSH private key")
    return "\n".join(lines) + "\n"


def sha512_hex(value: str, kind: str = "LAB_DEBIAN_IMAGE_SHA512") -> str:
    if not re.fullmatch(r"[0-9a-f]{128}", value):
        raise Refused(f"{kind}: not 128 lowercase hexadecimal digits")
    return value


def image_url(value: str, kind: str = "LAB_DEBIAN_IMAGE") -> str:
    """https only, a plain host, a path ending in .qcow2; no query, no credentials."""
    match = re.fullmatch(r"https://([a-z0-9.-]+)(/[A-Za-z0-9._/-]+\.qcow2)", value)
    if not match or ".." in match.group(2):
        raise Refused(f"{kind}: not an https:// URL of a .qcow2 file")
    host(match.group(1), kind)
    return value


@dataclass(frozen=True)
class Source:
    url: str
    sha512: str

    @property
    def filename(self) -> str:
        return self.url.rsplit("/", 1)[1]


def _settings(root: Path, environ: Mapping[str, str] | None) -> dict[str, str]:
    environ = os.environ if environ is None else environ
    found = {key: value for key, (value, _) in config.load(root, environ).items()}
    return found | {key: environ[key] for key in environ if key.startswith(("LAB_", "OPENWRT_"))}


def _source(root: Path, environ: Mapping[str, str] | None, name: str) -> Source:
    settings = _settings(root, environ)
    url, sha = f"LAB_{name}_IMAGE", f"LAB_{name}_IMAGE_SHA512"
    return Source(image_url(settings.get(url, ""), url), sha512_hex(settings.get(sha, ""), sha))


def debian_source(root: Path, environ: Mapping[str, str] | None = None) -> Source:
    """Where the services VM's base image comes from, and the SHA-512 it must have."""
    return _source(root, environ, "DEBIAN")


def alpine_source(root: Path, environ: Mapping[str, str] | None = None) -> Source:
    """Where the bastion's base image comes from, and the SHA-512 it must have."""
    return _source(root, environ, "ALPINE")


# the seed's placeholders and their checks; each value goes in as a JSON string
SEED_CHECKS: dict[str, Callable[[str], str]] = {
    "LAB_SSH_PUBLIC_KEY": lambda v: ssh_public_key(v, "secrets/lab_ed25519.pub"),
    "HOST_PUBLIC_KEY": lambda v: ssh_public_key(v, "secrets/services_host_ed25519.pub"),
    "HOST_PRIVATE_KEY": lambda v: openssh_private_key(v, "secrets/services_host_ed25519"),
    "SERVICES_CIDR": lambda v: lab_address(v.removesuffix("/24")) + "/24",
}


def render_yaml(template: str, values: Mapping[str, str],
                checks: Mapping[str, Callable[[str], str]] = SEED_CHECKS) -> str:
    """The template with every @NAME@ replaced by its checked value as a JSON string."""
    text = template
    for name in sorted(set(PLACEHOLDER.findall(template))):
        if name not in checks:
            raise Refused(f"@{name}@: no check for this placeholder")
        if name not in values:
            raise Refused(f"@{name}@: no value")
        text = text.replace(f"@{name}@", json.dumps(checks[name](values[name])))
    return text


def seed(root: Path, environ: Mapping[str, str] | None = None) -> list[File]:
    """The services VM's NoCloud seed: user-data, meta-data, network-config."""
    settings = _settings(root, environ)
    address = lab_address(settings.get("LAB_SERVICES_IP", "10.88.0.20"))
    values_ = {
        "LAB_SSH_PUBLIC_KEY": _secret(root, "lab_ed25519.pub"),
        "HOST_PUBLIC_KEY": _secret(root, "services_host_ed25519.pub"),
        "HOST_PRIVATE_KEY": _secret(root, "services_host_ed25519"),
        "SERVICES_CIDR": address + "/24",
    }
    out = []
    for name in ("user-data", "meta-data", "network-config"):
        out.append(File(name, render_yaml((root / DEBIAN / "seed" / name).read_text(), values_), 0o600))
    return out


# --- Alpine: the bastion -------------------------------------------------------------

ALPINE = Path("scripts/builders/alpine")


def ntp_source(value: str, kind: str = "LAB_NTP_UPSTREAM") -> str:
    """chrony's one line for the upstream: `pool <host> iburst`, the host checked."""
    match = re.fullmatch(r"pool (\S+) iburst\n", value)
    if not match:
        raise Refused(f"{kind}: not a pool line")
    host(match.group(1), kind)
    return value


BASTION_CHECKS: dict[str, Callable[[str], str]] = {
    "LAB_SSH_PUBLIC_KEY": lambda v: ssh_public_key(v, "secrets/lab_ed25519.pub"),
    "HOST_PUBLIC_KEY": lambda v: ssh_public_key(v, "secrets/bastion_host_ed25519.pub"),
    "HOST_PRIVATE_KEY": lambda v: openssh_private_key(v, "secrets/bastion_host_ed25519"),
    "NTP_SOURCE": ntp_source,
}


def bastion_seed(root: Path, environ: Mapping[str, str] | None = None) -> list[File]:
    """The bastion's NoCloud seed: user-data, meta-data, network-config."""
    settings = _settings(root, environ)
    upstream = settings.get("LAB_NTP_UPSTREAM", "pool.ntp.org").strip()
    values_ = {
        "LAB_SSH_PUBLIC_KEY": _secret(root, "lab_ed25519.pub"),
        "HOST_PUBLIC_KEY": _secret(root, "bastion_host_ed25519.pub"),
        "HOST_PRIVATE_KEY": _secret(root, "bastion_host_ed25519"),
        "NTP_SOURCE": f"pool {host(upstream, 'LAB_NTP_UPSTREAM')} iburst\n",
    }
    return [File(name, render_yaml((root / ALPINE / "seed" / name).read_text(), values_, BASTION_CHECKS), 0o600)
            for name in ("user-data", "meta-data", "network-config")]
