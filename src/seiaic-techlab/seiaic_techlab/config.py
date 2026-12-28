"""The settings of this machine: `.env.example` (committed, the defaults), then `.env`
(this machine's own, gitignored), then the shell - the same order Task loads them in
(`dotenv: ['.env', '.env.example']` of the root Taskfile, where the shell wins).
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Mapping
from pathlib import Path

EXAMPLE = ".env.example"
LOCAL = ".env"


def find_root(start: Path | None = None) -> Path:
    """The repository's root: the nearest directory up from `start` holding .github/bos.json."""
    here = (start or Path.cwd()).resolve()
    for path in (here, *here.parents):
        if (path / ".github" / "bos.json").is_file():
            return path
    raise FileNotFoundError(f"no .github/bos.json above {here}: not inside the setternet repository")


def parse(text: str) -> dict[str, str]:
    """KEY=value lines; blank lines and # comments skipped, one pair of quotes taken off."""
    values: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        values[key] = value
    return values


def read(path: Path) -> dict[str, str]:
    return parse(path.read_text(encoding="utf-8")) if path.is_file() else {}


def load(root: Path, environ: Mapping[str, str] | None = None) -> dict[str, tuple[str, str]]:
    """Every setting known to .env.example or .env, as {key: (value, where it came from)}."""
    environ = os.environ if environ is None else environ
    settings = {key: (value, EXAMPLE) for key, value in read(root / EXAMPLE).items()}
    settings |= {key: (value, LOCAL) for key, value in read(root / LOCAL).items()}
    for key in settings:
        if key in environ:
            settings[key] = (environ[key], "shell")
    return settings


def get(root: Path, key: str, default: str | None = None, environ: Mapping[str, str] | None = None) -> str:
    settings = load(root, environ)
    if key in settings:
        return settings[key][0]
    environ = os.environ if environ is None else environ
    if key in environ:
        return environ[key]
    if default is None:
        raise KeyError(f"{key} is set in neither {EXAMPLE}, {LOCAL} nor the shell")
    return default


def init(root: Path) -> bool:
    """.env made from .env.example when it is missing (0600: it may get secrets later)."""
    local = root / LOCAL
    if local.exists():
        return False
    shutil.copyfile(root / EXAMPLE, local)
    local.chmod(0o600)
    return True


def stamp(root: Path, path: Path, environ: Mapping[str, str] | None = None) -> bool:
    """The effective settings written to `path`, only when they changed: what a build watches,
    so a setting changed in the shell (not only in a file) makes the build run again."""
    text = "".join(f"{key}={value}\n" for key, (value, _) in sorted(load(root, environ).items()))
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True
