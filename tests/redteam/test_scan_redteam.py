"""The red team against the static scan: code with shell=True must make `task scan` fail.
Runs bandit with the same options as the Taskfile, on a file written for the test."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def scan_options() -> list[str]:
    taskfile = (ROOT / "Taskfile.yml").read_text()
    line = re.search(r"uv run --frozen bandit (.*) src/seiaic-techlab scripts/devtools ([^'\]]*)", taskfile)
    assert line, "the scan task's bandit line"
    return line[1].split() + line[2].split()


@pytest.mark.skipif(not shutil.which("uv"), reason="uv runs bandit")
@pytest.mark.parametrize(
    "code",
    [
        'import subprocess\nsubprocess.run("ls", shell=True)\n',
        "import os\nos.system('id')\n",
        "import pickle\npickle.loads(b'')\n",
        "eval(input())\n",
        "import yaml\nyaml.load('a')\n",
    ],
)
def test_dangerous_code_fails_the_scan(tmp_path, code):
    sample = tmp_path / "sample.py"
    sample.write_text(code)
    result = subprocess.run(["uv", "run", "--frozen", "bandit", *scan_options(), str(sample)], cwd=ROOT, capture_output=True)
    assert result.returncode == 1, result.stdout.decode()[-400:]
