# Contributing to setternet

The setternet connects BOS workshops of one owner, and zones of organizations,
into one system. Its first milestone is an armored development lab on one
host (`docs/devlog/ROADMAP.md`). By taking part you agree to follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

Polish and English are both welcome in issues and discussions. Code, comments
and documentation are written in English.

## Setting up

You need [Task](https://taskfile.dev), [uv](https://docs.astral.sh/uv/) (Python),
Node.js with npm (git hooks and the BOS core), and the [GitHub CLI](https://cli.github.com).

```sh
git clone https://github.com/Sarverott/setternet.git
cd setternet && git switch development
task init MEMBER=<your-name>
```

The lab itself needs OpenTofu and libvirt with QEMU/KVM on its host (Debian or
Ubuntu LTS): `task setup` installs them with sudo (`task setup DRY_RUN=1` shows
the commands first), `task setup:check` says what is there.

## The way of a change

```mermaid
flowchart LR
    issue["issue<br/>feature, bug, request or inquiry"]
    branch["dev-&lt;MEMBER&gt;/&lt;category&gt;/&lt;short-title&gt;<br/>a commit per change"]
    member["dev/&lt;MEMBER&gt;<br/>a pull request per issue"]
    dev["development<br/>the member's branch lands"]
    loop["revision, testing, releasing, master<br/>the BOS craft loop"]
    issue --> branch --> member --> dev --> loop
```

1. **An issue first**, with exactly one label: `feature`, `bug`, `request` or
   `inquiry`. `task issue:new -- feature "OpenWrt gateway VM"` opens it and
   starts its branch; `task issue:start -- <n>` starts the branch of an issue
   that is already open.
2. **One commit per change**, with a conventional message
   (`type(scope): subject`, e.g. `feat(gateway): WireGuard peer from .env`).
   The commit-msg hook checks it with commitizen; `task commit` asks for one
   step by step. Never `--no-verify`.
3. **One pull request per issue**: `task issue:pr` pushes the branch and opens
   the pull request into `dev/<MEMBER>` with `Closes #<n>`.
4. **`dev/<MEMBER>` lands in `development`** by its own pull request, once a
   batch of issues is in.
5. **Versions move by themselves** (`.github/workflows/bump.yml`): PATCH when
   a pull request is merged into `development`, MINOR when one is merged into
   `master`, MAJOR when a milestone is closed. Commitizen writes
   `.github/bos.json` `versioning.numbers` first (the source), then
   `pyproject.toml`, `uv.lock`, `package.json`, `src/seiaic-techlab/seiaic_techlab/__init__.py`
   and `CHANGELOG.md`, and tags `v<version>`; every bump is pushed to
   `releasing` and released on GitHub (patch versions as pre-releases).
   After a bump, take `development` into your `dev/<MEMBER>` before you go on.

The hooks: `commit-msg` (commitizen), `pre-commit` (`task check`), `pre-push`
(the branch's name).
