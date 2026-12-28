"""The ways of work in setternet: one issue, one branch, one pull request.

    issue (feature | bug | request | inquiry)
      → dev-<MEMBER>/<category>/<short-title>   one branch per issue, a commit per change
      → dev/<MEMBER>                            pull request per issue ("Closes #<n>")
      → development                             the member's branch lands, then the BOS loop

Run through Task (`task issue:new`, `task issue:start`, `task issue:pr`, `task branch:check`,
`task version`) or as `uv run python scripts/devtools/flow.py <command>`.
The member comes from $MEMBER, else from `git config bos.member`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # scripts/devtools/flow.py → the repository

# the labels of issues and the middle part of a branch's name
CATEGORIES = ("feature", "bug", "request", "inquiry")
# branches of the BOS loop (.github/bos.json)
STATIONS = ("master", "development", "revision", "testing", "releasing", "rejection")

MEMBER = r"[A-Za-z0-9][A-Za-z0-9_.-]*"
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ISSUE_BRANCH = re.compile(rf"^dev-(?P<member>{MEMBER})/(?P<category>{'|'.join(CATEGORIES)})/(?P<title>{SLUG})$")
MEMBER_BRANCH = re.compile(rf"^dev/(?P<member>{MEMBER})$")
BOT_BRANCH = re.compile(r"^dependabot/.+$")

MAX_SLUG = 48


def slug(title: str) -> str:
    """A title as the last part of a branch: lower case, words joined by '-', at most 48 chars."""
    words = re.sub(r"[^a-z0-9]+", " ", title.lower()).split()
    out = ""
    for word in words:
        candidate = f"{out}-{word}" if out else word
        if len(candidate) > MAX_SLUG:
            break
        out = candidate
    return out or "untitled"


def issue_branch(member: str, category: str, title: str) -> str:
    if category not in CATEGORIES:
        raise ValueError(f"category {category!r} is not one of {', '.join(CATEGORIES)}")
    return f"dev-{member}/{category}/{slug(title)}"


def classify(branch: str) -> tuple[str, str | None]:
    """What a branch is: (kind, the branch it lands in). Kind 'unknown' breaks the rules."""
    if branch in STATIONS:
        return "station", None
    if m := ISSUE_BRANCH.match(branch):
        return "issue", f"dev/{m['member']}"
    if MEMBER_BRANCH.match(branch):
        return "member", "development"
    if BOT_BRANCH.match(branch):
        return "bot", "dev/dependabot"
    return "unknown", None


def check_branch(branch: str, base: str | None = None) -> str | None:
    """None when the branch follows the rules (and goes into the right base), else what is wrong."""
    kind, into = classify(branch)
    if kind == "unknown":
        return (
            f"branch {branch!r} breaks the rules: dev-<MEMBER>/<{'|'.join(CATEGORIES)}>/<short-title>, "
            f"dev/<MEMBER>, or a station of the loop"
        )
    if base and into and base != into:
        return f"{branch} goes into {into}, not into {base}"
    return None


def current_branch() -> str:
    """The branch being worked on; in a pull request's CI run the head branch (HEAD is detached there)."""
    import os

    return os.environ.get("GITHUB_HEAD_REF") or run("git", "branch", "--show-current")


def category_of(labels: list[str]) -> str:
    found = [label for label in labels if label in CATEGORIES]
    if len(found) != 1:
        raise ValueError(f"the issue needs exactly one label of {', '.join(CATEGORIES)}, it has {found or 'none'}")
    return found[0]


# --- versions -------------------------------------------------------------------------


def versions(root: Path = ROOT) -> dict[str, str | None]:
    """The version written in every file that holds one; bos.json is the source (Q6),
    commitizen keeps the others equal to it."""
    numbers = json.loads((root / ".github/bos.json").read_text()).get("versioning", {}).get("numbers")
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    name, pyproject = project["name"], project["version"]
    lock = None
    if (root / "uv.lock").exists():
        lock = next(
            (p["version"] for p in tomllib.loads((root / "uv.lock").read_text()).get("package", []) if p["name"] == name),
            None,
        )
    package = json.loads((root / "package.json").read_text()).get("version")
    cargo = None
    if (root / "Cargo.toml").exists():
        cargo = tomllib.loads((root / "Cargo.toml").read_text()).get("package", {}).get("version")
    init = re.search(r'^__version__\s*=\s*"([^"]+)"', (root / "src/seiaic-techlab/seiaic_techlab/__init__.py").read_text(), re.M)
    return {
        ".github/bos.json": ".".join(map(str, numbers)) if numbers else None,
        "pyproject.toml": pyproject,
        "uv.lock": lock,
        "package.json": package,
        "src/seiaic-techlab/seiaic_techlab/__init__.py": init[1] if init else None,
        "Cargo.toml": cargo,
    }


# --- git and gh -----------------------------------------------------------------------


def run(*cmd: str, capture: bool = True) -> str:
    result = subprocess.run(cmd, cwd=ROOT, check=True, text=True, capture_output=capture)
    return result.stdout.strip() if capture else ""


def member() -> str:
    import os

    name = os.environ.get("MEMBER") or subprocess.run(
        ["git", "config", "bos.member"], cwd=ROOT, text=True, capture_output=True
    ).stdout.strip()
    if not name or not re.fullmatch(MEMBER, name):
        sys.exit("who are you? set MEMBER=<name> or `git config bos.member <name>` (e.g. Sarverott, Cleo)")
    return name


def branch_exists(name: str) -> bool:
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", name], cwd=ROOT, capture_output=True).returncode == 0


def start(number: int) -> None:
    issue = json.loads(run("gh", "issue", "view", str(number), "--json", "title,labels,state"))
    if issue["state"] != "OPEN":
        sys.exit(f"issue #{number} is {issue['state'].lower()}")
    category = category_of([label["name"] for label in issue["labels"]])
    who = member()
    base = f"dev/{who}"
    if not branch_exists(base):
        run("git", "branch", base, "development")
        print(f"made {base} from development")
    name = issue_branch(who, category, issue["title"])
    run("git", "switch", "-c", name, base, capture=False)
    run("git", "config", f"branch.{name}.issue", str(number))
    print(f"{name}  (issue #{number}: {issue['title']})")


def new(category: str, title: str, body: str) -> None:
    if category not in CATEGORIES:
        sys.exit(f"category must be one of {', '.join(CATEGORIES)}")
    url = run("gh", "issue", "create", "--title", title, "--label", category, "--body", body or title)
    print(url)
    start(int(url.rstrip("/").rsplit("/", 1)[1]))


def pr(draft: bool) -> None:
    name = run("git", "branch", "--show-current")
    kind, into = classify(name)
    if kind != "issue":
        sys.exit(f"{name} is not an issue's branch (dev-<MEMBER>/<category>/<title>)")
    number = subprocess.run(
        ["git", "config", f"branch.{name}.issue"], cwd=ROOT, text=True, capture_output=True
    ).stdout.strip()
    if not number:
        sys.exit(f"no issue is linked to {name}: git config branch.{name}.issue <n>")
    title = json.loads(run("gh", "issue", "view", number, "--json", "title"))["title"]
    run("git", "push", "-u", "origin", name, capture=False)
    run("git", "push", "origin", into, capture=False)
    cmd = ["gh", "pr", "create", "--base", into, "--head", name, "--title", title, "--body", f"Closes #{number}"]
    if draft:
        cmd.append("--draft")
    run(*cmd, capture=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="flow", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start", help="a branch for an open issue, from dev/<MEMBER>")
    p.add_argument("issue", type=int)
    p = sub.add_parser("new", help="open an issue on GitHub and start its branch")
    p.add_argument("category", choices=CATEGORIES)
    p.add_argument("title")
    p.add_argument("--body", default="")
    p = sub.add_parser("pr", help="push the issue's branch and open its pull request into dev/<MEMBER>")
    p.add_argument("--draft", action="store_true")
    p = sub.add_parser("check-branch", help="fail when a branch breaks the naming rules or targets a wrong base")
    p.add_argument("branch", nargs="?")
    p.add_argument("--base", help="the branch it is merged into (default: $GITHUB_BASE_REF in a pull request)")
    sub.add_parser("check-versions", help="fail when the files hold different versions")
    sub.add_parser("name", help="the branch name an issue would get").add_argument("words", nargs=2, metavar=("category", "title"))

    args = parser.parse_args(argv)
    match args.command:
        case "start":
            start(args.issue)
        case "new":
            new(args.category, args.title, args.body)
        case "pr":
            pr(args.draft)
        case "name":
            print(issue_branch(member(), *args.words))
        case "check-branch":
            import os

            branch = args.branch or current_branch()
            base = args.base or os.environ.get("GITHUB_BASE_REF") or None
            if problem := check_branch(branch, base):
                print(problem, file=sys.stderr)
                return 1
            kind, into = classify(branch)
            print(f"{branch}: {kind}" + (f" → {into}" if into else ""))
        case "check-versions":
            found = versions()
            for path, version in found.items():
                print(f"{version or '-':<10} {path}")
            if len(set(found.values())) != 1 or None in found.values():
                print("versions differ: bump only with `task bump` (commitizen)", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
