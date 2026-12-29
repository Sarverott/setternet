# setternet — guide for agents

The setternet is the network of BOS hosts of one owner, and of zones of
organizations that trust each other (`bos-skillset/docs/glossary/setternet.md`).
This repository is where it gets built: a BOS project that extends what a
BOS code crafting station can do. **Milestone 1 (the MVP)** is the armored dev
lab of the gist linked from `README.md`: one Debian/Ubuntu LTS host, KVM/libvirt
+ OpenTofu, an OpenWrt + WireGuard gateway, a Podman + Traefik services VM and
a Parrot OS dev VM (`docs/devlog/ROADMAP.md`). Why, and where the trio
BOS-Setternet-Skriptonus goes: `docs/devlog/VISION.md`. The older scrapnotes
in `docs/devlog/` are plans for later milestones. The lab's control in Python
with uv (`src/seiaic-techlab/`), the core in C and Rust (`src/setternet/`),
procedures in Task, licence MIT.

The workshop-level rules in `~/__WORKSHOP/AGENTS.md` still apply. Who you work
with and how a session goes: `../Sarverott/AGENTS.md` and `../Sarverott/docs/agents/`.

## Rules

1. **Who may commit.** Only members listed in `.github/AUTHORS`. An agent not
   listed there leaves its edits uncommitted in the working tree and says what
   it changed and why; a member commits them or confirms the agent by writing
   it into `AUTHORS`. A confirmed AI signs every commit with its name and the
   model it runs on, e.g. `Co-Authored-By: Cleo (Claude Opus 5.5) <noreply@anthropic.com>`.
2. **Issue, branch, pull request** (`.github/CONTRIBUTING.md`, `scripts/devtools/flow.py`).
   Every feature, bug, request or inquiry is an issue with that one label. Its
   work goes on `dev-<MEMBER>/<category>/<short-title>` (made from
   `dev/<MEMBER>` by `task issue:start -- <n>`), one conventional commit per
   change (`type(scope): subject`, checked by commitizen), and one pull request
   into `dev/<MEMBER>` (`task issue:pr`). `dev/<MEMBER>` lands in `development`,
   then the BOS loop (`.github/bos.json`, `task flow`). Never on `master`,
   never `--no-verify`. Opening issues and pull requests, `master`, tags,
   releases and repository settings are asked for first.
3. **Tasks arrive as `NOTE:` / `TODO:` lines** (in READMEs, drafts and Taskfiles
   too). Build what is concrete, keep the note in place, add `ANSWER:` below it,
   and report the notes you left with the question that blocks them.
4. **Scrapnotes in `docs/devlog/` are kept as written.**
   `scrapnote-<UNIXUSAT>.<name>.md` (UNIXUSAT: the note's birth, Unix
   milliseconds) are read, quoted and linked, never rewritten. Plans made
   from them go to `ROADMAP.md` / `TODO.md`.
5. **Small scale first.** The drafts list dozens of protocols (WireGuard,
   Matrix, NATS, Cosmos SDK, IPFS...). Nothing is added to the stack before a
   question about it is answered in `docs/devlog/ORDERS.md`.
6. **Work for another repository** (bos-skillset, skriptonus, rs-tech-infra,
   apokaliptium) goes to `~/__WORKSHOP/forge/NOTES-for-repositories.md`,
   never into that repository itself.
7. **One version, one bumper.** `.github/bos.json` `versioning.numbers` is
   the source (Q6); `pyproject.toml`, `uv.lock`, `package.json`,
   `src/seiaic-techlab/seiaic_techlab/__init__.py` and `Cargo.toml` hold the
   same version (CMake reads bos.json itself) (`task version`). Only
   commitizen (provider `bos` in `src/seiaic-techlab/seiaic_techlab/_cz.py`) changes it, run by
   `.github/workflows/bump.yml` on events (Q7): PATCH per pull request merged
   into `development`, MINOR on `master`, MAJOR per closed milestone. Never
   bump by hand on a member's branch.
8. **Scripts live in `scripts/`, never inside YAML** (#80). A Taskfile's `cmds` and a
   workflow's `run` call one script each (`scripts/<group>/<name>.sh`, the workflows' in
   `scripts/ci/`); values reach a script through the environment or as arguments, never
   pasted into its text (`${{ ... }}` inside `run:` is refused). Configuration a builder uses
   sits beside its script (`scripts/builders/<image>/`), and settings go into it only through
   `seiaic-techlab`, checked. `tests/test_inline_scripts.py` enforces the first part.

## Questions and plans

| It is | It goes to |
| ----- | ---------- |
| the owner's words | `docs/devlog/INQUIRIES.md` / `ORDERS.md` (or the chat) |
| a plan | `docs/devlog/ROADMAP.md` (milestones), `TODO.md` (`## Phase <n>: <title>`, `- [ ]` items) |
| the architecture of a part, before it is built | `openspec/changes/<change>/` (proposal, design with threats, tasks, spec); built ones in `openspec/specs/` |
| the owner's words, once acted on | `docs/changelog/phase-<n>.md`, word for word, with each **Decision:** |
| a question for the owner | `docs/devlog/BRAINSTORM.md` as `## Q<n>. <title>` with a *Lean:* |
| an agent's findings, what was not verified | `docs/.agents/NOTES.md` |
| a problem met and solved, or one an agent cannot solve | `docs/almanac/`: its case in `cataclistics/`, a line in its topic in `solutions/` |

`docs/devlog/README.md` says how a batch moves.

## Commands

| Command | What it does |
| ------- | ------------ |
| `task` | every task of the project |
| `task init MEMBER=<name>` | this clone: `uv sync`, `npm ci` (git hooks), who you are |
| `task setup` / `task setup:check` | this host: OpenTofu, libvirt and the rules of `virbr-ctl` installed (sudo; `DRY_RUN=1` only prints; the rules alone: `task setup:firewall`) / what is there |
| `task lab:up` / `task lab:peer` / `task lab:net-check` | the lab on this host (OpenTofu + libvirt) / the local WireGuard test peer / the kill-switch checked from lab-client |
| `task lab:ssh -- bastion\|gateway\|client\|services [cmd]` / `task lab:down` | into a lab machine, through lab-bastion (bastion and services as `lab`, their host keys pinned before boot; the gateway over virbr-wan) / the lab removed (images and secrets stay; the bastion's vault and log disks go with it) |
| `task lab:console -- gateway\|client` | a machine's serial console, by `LAB_CONSOLE_MODE` (`ssh`, `password`, `bastion`; `.env`, defaults in `.env.example`) |
| `task lab:logs` | the lab's logs, filed by lab-bastion by sender address, into `data/logs-cache/<machine>/` (`seiaic-techlab logs pull`) |
| `uv run seiaic-techlab ssh trust\|run\|forget <machine>` | a command on a lab machine over SSH, its host key pinned (`secrets/known_hosts`), through lab-bastion |
| `uv run seiaic-techlab api serve` | the lab API on 127.0.0.1:8750, read-only, token in `secrets/api.token` (`docs/api/openapi.json`) |
| `uv run seiaic-techlab containers ps\|run\|stop\|rm [--on <machine>]` | containers through Podman, hardened and checked (`docs/code/containers.md`) |
| `uv run seiaic-techlab ai models\|chat` | an OpenAI-compatible endpoint (Ollama, LiteLLM) on allowed hosts only |
| `uv run seiaic-techlab mcp serve` | the lab's tools for AI agents over MCP (stdio), read-only unless `LAB_MCP_ALLOW_ACTIONS=1` |
| `uv run seiaic-techlab android info\|shell <host>` | Android over ADB/TCP with the lab's key (`secrets/adbkey`), private addresses only |
| `uv run seiaic-techlab config` | the settings that count (shell, `.env`, `.env.example`) and where each comes from |
| `task check` | branch name, anatomy, versions, the security scan, tests (the pre-commit hook) |
| `task scan` / `task secrets:scan` | bandit on the Python code / trufflehog over the git history |
| `task spec:list` / `task spec:validate` | the plans of `openspec/` (OpenSpec): changes in progress and specs built / checked strictly |
| `task browser:snapshot -- <url>` / `task browser:test` | a snapshot of a lab page in headless Chromium (Puppeteer) / its allow-list's red-team test |
| `task core:build` / `task core:test` | the core of `src/setternet/` (CMake + cargo) / its Rust and C tests (CI runs them) |
| `task issue:new -- <category> "<title>"` / `issue:start -- <n>` / `issue:pr` | the way of one issue |
| `task commit` / `task bump` | a conventional commit / the next version (commitizen) |
| `task status` | the workshop as BOS sees it, findings about this project included |
| `task anatomy` | which parts of the standard anatomy this project lacks |
| `task flow` | the craft loop of `.github/bos.json` |
| `task devlog:state` | where the project stands (phases, questions, orders) |
| `task authors` | `.github/AUTHORS` from the commits (asks before writing) |
| `task bos -- <model> <tool>` | any command of the BOS core |

The `bos` command is taken from npm (`blacksmith-organization-system@latest`;
1.15 or newer understands the `dev-<MEMBER>/*` feeders)
unless `BOS` names another, e.g. `BOS="node <core>/src/cli.ts" task flow`.

## Layout

```
README.md          what it is; the owner's TODO notes
AGENTS.md          this guide (CLAUDE.md imports it)
Taskfile.yml       procedures; docs/devlog/Taskfile.yml as devlog:
pyproject.toml     the Python project (uv), commitizen's settings; uv.lock
package.json       the version's twin, husky for the git hooks (.husky/)
compose.yml        empty, kept from the old layout
src/seiaic-techlab/ the Python control of the lab: package seiaic_techlab, command seiaic-techlab;
                   _cz.py: commitizen's bos provider
src/setternet/     the core, in C and Rust only (CMakeLists.txt, Cargo.toml in the root)
tests/             pytest
scripts/           instal.sh (the setup wizard, .env defaults) and what it runs:
  setup/           dependencies, common tools, network config, .env read/write
  procedures/      common protocols and tasks (Python)
  builders/        one folder per image, binary, container or VM to build
    openwrt/       build.sh, first-boot.sh, <role>/config.uci: OpenWrt images via Image Builder (Docker)
    debian/        build.sh, customize.txt, files/, seed/: lab-services' image (virt-customize in a container)
    alpine/        build.sh, customize.txt, files/, seed/: lab-bastion's image, the same way
    guestfs/       Dockerfile: setternet-guestfs, libguestfs with its own kernel, for both
  ci/              the GitHub workflows' steps (the YAML only calls them; values by environment)
  devtools/        flow.py: the way from issue to branch to pull request; branch and version checks;
                   anatomy.sh, scrapnote.sh (the Taskfiles' steps)
services/          the lab as code: main.tf (OpenTofu root), Taskfile.yml (lab:), compose.yml
  services-vm/     phase 2: lab-services (main.tf), Debian with rootless Podman
  bastion/         phase 4: lab-bastion (main.tf), Alpine on virbr-lab and virbr-ctl, its vault and log disks
  network/         phase 1: pool, virbr-wan/-lab/-mgmt/-ctl, lab-gateway, lab-client (main.tf);
                   the test peer (compose.yml), net-check.sh, lab-ssh.sh
  containers/      the services VM's containers (Podman compose)
data/              manifest.json, compose.yml; logs-cache/, images/ (built images; gitignored)
secrets/           the lab's keys (task lab:secrets); gitignored, never committed
docs/              README.md (the index), GETTING_STARTED.md, INSTALLATION.md
  lab/  workflow/  chapters, one topic per file
  glossary/        the project's own words, one page each
docs/devlog/       VISION, ROADMAP, TODO, BRAINSTORM, ORDERS, INQUIRIES, scrapnotes
docs/changelog/    the owner's words per phase, append-only
docs/.agents/      agents' own notes; the owner reads, agents write
.github/           bos.json (loop + feeders), AUTHORS, issue templates, community files
```
