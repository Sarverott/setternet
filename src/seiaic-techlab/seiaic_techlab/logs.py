"""The lab's logs, pulled from lab-bastion into data/logs-cache/ (add-bastion).

Every lab machine sends its logs to the bastion over TCP (rsyslog there, port 514), which files
them by the address the connection came from, never by the name a line claims:

    on the bastion   /var/log/lab/<address>/<YYYY-MM-DD>.log
    on this host     data/logs-cache/<machine>/<YYYY-MM-DD>.log   (`seiaic-techlab logs pull`)

The pull is one `tar` over SSH (the bastion's pinned key, as user lab, who may read the logs).
What comes back is treated as hostile: the archive is never extracted as it stands. Only
regular files named `<address>/<date>.log` with an address of virbr-lab are taken, and each is
written to a path made here from the address's machine name and the date, so no name in the
archive can point outside data/logs-cache/ (a member such as ../../.ssh/x is skipped).
"""

from __future__ import annotations

import io
import ipaddress
import os
import re
import tarfile
from dataclasses import dataclass, field
from pathlib import Path

from . import remote
from .guard import Refused

CACHE = Path("data/logs-cache")
LAB_NETWORK = ipaddress.IPv4Network("10.88.0.0/24")
MEMBER = re.compile(r"(?:\./)?(\d{1,3}(?:\.\d{1,3}){3})/(\d{4}-\d{2}-\d{2})\.log")
# the most a pull may bring: more stops it (the bastion's log disk is 2 GiB)
CAP = 512 * 1024 * 1024


@dataclass
class Pulled:
    written: list[Path] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)


def names(root: Path) -> dict[str, str]:
    """The lab's addresses on virbr-lab and the machine each belongs to."""
    machines = remote.targets(root)
    return {
        "10.88.0.1": "gateway",
        "10.88.0.10": "bastion",
        machines["client"].host: "client",
        machines["services"].host: "services",
    }


def _address(text: str) -> str | None:
    try:
        address = ipaddress.IPv4Address(text)
    except ValueError:
        return None
    return text if address in LAB_NETWORK and str(address) == text else None


def unpack(root: Path, archive: bytes) -> Pulled:
    """The archive's log files written under data/logs-cache/<machine>/; the rest skipped."""
    known = names(root)
    cache = root / CACHE
    out = Pulled()
    try:
        tar = tarfile.open(fileobj=io.BytesIO(archive), mode="r:")
    except tarfile.TarError:
        raise Refused("the bastion's answer is not a tar archive") from None
    with tar:
        for member in tar:
            if member.isdir():
                continue  # nothing is made from a directory entry; the paths are made here
            match = MEMBER.fullmatch(member.name)
            address = _address(match.group(1)) if match else None
            if not match or not address or not member.isfile():
                out.skipped.append(member.name)
                continue
            machine = known.get(address, "unknown-" + address)
            target = cache / machine / f"{match.group(2)}.log"
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            source = tar.extractfile(member)
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, "wb") as sink:
                while chunk := source.read(1024 * 1024):
                    sink.write(chunk)
            out.written.append(target)
    return out


def pull(root: Path, run=remote.run) -> Pulled:
    """The lab's logs from the bastion into data/logs-cache/."""
    # lost+found (root's, 0700) is the log disk's own: lab cannot read it, and tar would fail
    result = run(root, "bastion", ["tar", "-C", "/var/log/lab", "--exclude=lost+found", "-cf", "-", "."],
                 timeout=120.0, cap=CAP)
    if result.truncated:
        raise Refused(f"the lab's logs are bigger than {CAP // (1024 * 1024)} MiB: nothing written")
    if result.exit_status != 0:
        raise Refused(f"tar on the bastion failed: {result.stderr.decode(errors='replace')[:200]}")
    return unpack(root, result.stdout)
