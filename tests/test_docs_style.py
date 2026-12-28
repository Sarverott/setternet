"""The docs stay plain, legitimate Markdown (docs/workflow/writing-docs.md):

- no arrows or box-drawing characters in text: a flow is a sentence, a list, a table or
  a Mermaid diagram (```mermaid blocks are diagrams, their syntax is not checked here);
- every relative link points to a file that exists.

Kept as written, so not checked: scrapnotes (docs/devlog/scrapnote-*), the owner's words
(docs/changelog/), commitizen's CHANGELOG.md, and the owner's lowercase readme.md drafts.
"""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ARROWS = re.compile(r"[\u2190-\u21ff\u2500-\u257f\u25b2-\u25c4\u27f0-\u27ff]|(?<![<!-])->|<-(?!-)")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def kept_as_written(path: str) -> bool:
    name = Path(path).name
    return (
        name.startswith("scrapnote-")
        or path.startswith("docs/changelog/")
        or path == "CHANGELOG.md"
        or name == "readme.md"
    )


def markdown_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [p for p in out.stdout.split() if not kept_as_written(p) and (ROOT / p).is_file()]


def prose_lines(text: str):
    """(number, line) of every line outside fenced blocks, inline code taken out."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark:
            fence = None if fence and line.strip().startswith(fence) else (fence or mark[1])
            continue
        if fence is None:
            yield number, re.sub(r"`[^`]*`", "", line)


FILES = markdown_files()


@pytest.mark.parametrize("path", FILES)
def test_no_arrows_or_box_drawing(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    found = [f"{path}:{n}: {line.strip()[:80]}" for n, line in prose_lines(text) if ARROWS.search(line)]
    assert not found, "write the flow in words, a list, a table or a mermaid block:\n" + "\n".join(found)


@pytest.mark.parametrize("path", FILES)
def test_relative_links_resolve(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    broken = []
    for n, line in prose_lines(text):
        for target in LINK.findall(line):
            if re.match(r"^[a-z]+:|^#|^mailto:", target):
                continue
            file = target.split("#", 1)[0]
            if file and not (ROOT / path).parent.joinpath(file).exists():
                broken.append(f"{path}:{n}: {target}")
    assert not broken, "broken links:\n" + "\n".join(broken)


def test_the_checker_itself():
    assert ARROWS.search("a → b") and ARROWS.search("a -> b") and ARROWS.search("│")
    assert not ARROWS.search("<!-- a comment -->") and not ARROWS.search("a - b")
    lines = dict(prose_lines("x → y\n```mermaid\na --> b\n```\n`a -> b` z\n"))
    assert 1 in lines and 3 not in lines and "->" not in lines[5]
