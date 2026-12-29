"""Checks of lab-bastion's OpenTofu files, used by tests/test_bastion.py on the real files and by
the red team on hostile ones (add-bastion, #86)."""

import re
from pathlib import Path

from seiaic_techlab import console

REPO = Path(__file__).resolve().parents[2]

def ctl_attachments(texts: dict[str, str]) -> list[str]:
    """The OpenTofu files (by name) that attach a machine to virbr-ctl."""
    found = []
    for name, text in texts.items():
        for block in re.findall(r"interfaces\s*=\s*\[(.*?)\n\s*\]", text, re.S):
            if re.search(r"network\s*=\s*[^\n]*ctl", block):
                found.append(name)
    return found


def tofu_files() -> dict[str, str]:
    return {str(p.relative_to(REPO)): p.read_text() for p in (REPO / "services").rglob("*.tf") if ".terraform" not in p.parts}


def console_listen(tf: str) -> dict[str, str]:
    """console_listen of services/network/main.tf, as a map of mode to address."""
    block = re.search(r"console_listen\s*=\s*\[(.*?)\n\s*\]", tf, re.S).group(1)
    return dict(re.findall(r'mode\s*=\s*"([^"]*)",\s*host\s*=\s*"([^"]*)"', block))


def console_listen_is_safe(listen: dict[str, str]) -> bool:
    """Never every address; in mode bastion, 10.77.0.1 and nothing else."""
    if any(address in ("0.0.0.0", "::", "") for address in listen.values()):
        return False
    loopback_mode, bastion_mode = console.WITH_PASSWORD
    return listen.get(bastion_mode) == "10.77.0.1" and listen.get(loopback_mode) == "127.0.0.1"
