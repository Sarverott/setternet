"""No scripts written inside Taskfiles or GitHub workflows (#80).

A script inside YAML is hard to read, cannot be checked by `sh -n` or tested on its own,
and invites pasting values into shell (`${{ ... }}` in a workflow's `run:` is the classic
injection). Scripts live in scripts/<group>/ (scripts/ci/ for the workflows), their
configuration beside the script that uses it; YAML only calls them, and values reach
them through the environment.
"""

import re
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
FILES = sorted(
    p for p in subprocess.run(["git", "ls-files", "*Taskfile.yml", ".github/workflows/*.yml"],
                              cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
)


def commands(node):
    """Every shell command of a Taskfile (cmds) or a workflow (run), wherever it sits."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "run" and isinstance(value, str):
                yield value
            elif key in ("cmds", "cmd"):
                for item in value if isinstance(value, list) else [value]:
                    if isinstance(item, str):
                        yield item
                    elif isinstance(item, dict) and isinstance(item.get("cmd"), str):
                        yield item["cmd"]
                    else:
                        yield from commands(item)
            else:
                yield from commands(value)
    elif isinstance(node, list):
        for item in node:
            yield from commands(item)


def test_there_are_files_to_check():
    assert any("workflows" in f for f in FILES) and "Taskfile.yml" in FILES


@pytest.mark.parametrize("path", FILES)
def test_no_multi_line_scripts(path):
    data = yaml.safe_load((REPO / path).read_text())
    for command in commands(data):
        assert "\n" not in command.strip(), f"{path}: a script inside YAML; move it to scripts/:\n{command}"


@pytest.mark.parametrize("path", [f for f in FILES if "workflows" in f])
def test_no_expressions_inside_run(path):
    data = yaml.safe_load((REPO / path).read_text())
    for command in commands(data):
        assert "${{" not in command, f"{path}: an expression pasted into shell; pass it by env: {command}"


@pytest.mark.parametrize("script", sorted(str(p.relative_to(REPO)) for p in (REPO / "scripts").rglob("*.sh")))
def test_scripts_parse(script):
    shell = "bash" if (REPO / script).read_text().startswith("#!/usr/bin/env bash") else "sh"
    subprocess.run([shell, "-n", str(REPO / script)], check=True)


def test_called_scripts_exist_and_run():
    for path in FILES:
        text = (REPO / path).read_text()
        for script in re.findall(r"scripts/ci/[a-z-]+\.sh", text):
            assert (REPO / script).is_file(), f"{path} calls {script}, which is missing"
            assert (REPO / script).stat().st_mode & 0o111, f"{script} is not executable"
