"""The version provider `bos` of commitizen (decision Q6, changelog phase 1).

`.github/bos.json` → `versioning.numbers` ([major, minor, patch]) is the source of the
version. `cz bump` writes it there first, then into pyproject.toml and uv.lock (as the
`uv` provider does); package.json and `__init__.py` follow through `version_files`.
Used only by commitizen, a development dependency: never imported by the package itself.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from commitizen.providers.uv_provider import UvProvider

BOS_JSON = Path(".github/bos.json")
NUMBERS = re.compile(r'("numbers"\s*:\s*)\[[^\]]*\]')


def numbers_of(text: str) -> list[int]:
    numbers = json.loads(text).get("versioning", {}).get("numbers")
    if not (isinstance(numbers, list) and len(numbers) == 3 and all(isinstance(n, int) and n >= 0 for n in numbers)):
        raise ValueError(f"{BOS_JSON}: versioning.numbers must be [major, minor, patch], it is {numbers!r}")
    return numbers


def with_numbers(text: str, version: str) -> str:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"{version!r}: bos.json holds only major.minor.patch, no pre-release or build")
    numbers_of(text)  # the field must be there and valid before it is rewritten
    # only the array is rewritten, so the rest of the file keeps its look
    return NUMBERS.sub(lambda m: f"{m[1]}[{', '.join(version.split('.'))}]", text, count=1)


class BosProvider(UvProvider):
    def get_version(self) -> str:
        return ".".join(map(str, numbers_of(BOS_JSON.read_text(encoding=self._get_encoding()))))

    def set_version(self, version: str) -> None:
        text = BOS_JSON.read_text(encoding=self._get_encoding())
        self._write_text(BOS_JSON, with_numbers(text, version))
        super().set_version(version)
