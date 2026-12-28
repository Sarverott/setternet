# TODO

## Phase 1: a proper BOS project

The README's TODO: "reshaping this project to be proper BOS project".

- [x] standard anatomy: `LICENSE`, `AGENTS.md` + `CLAUDE.md`, `Taskfile.yml`, `src/`, `tests/`, `.github/`
- [x] the craft loop in `.github/bos.json`, `.github/AUTHORS`, community files
- [x] the devlog: README, TODO, ROADMAP, BRAINSTORM, ORDERS, INQUIRIES, Taskfile
- [x] licence MIT, as the gist says
- [x] Python project with uv (`pyproject.toml`, `src/setternet/`), `package.json` for the hooks
- [x] one version in pyproject.toml, uv.lock, package.json, `__init__.py`; bumped only by commitizen (`task bump`)
- [x] `.github/bos.json` `versioning.numbers` as the version's source (Q6): commitizen provider `bos`
- [x] the owner's drafts renamed `scrapnote-<UNIXUSAT>.<name>.md`; VISION.md
- [x] answers Q2-Q6 moved into the changelog
- [x] conventional commits checked by commitizen (husky `commit-msg`), `task check` before every commit
- [x] issue → `dev-<MEMBER>/<category>/<title>` → `dev/<MEMBER>` → `development`: `scripts/devtools/flow.py`, feeders in `bos.json`, issue templates, `task github:labels`
- [ ] the four labels on GitHub (`task github:labels`, owner's move)
- [ ] branches `dev/Sarverott`, `revision`, `testing`, `releasing`, `rejection` on GitHub (owner's move)
- [x] CI: `task check` and `cz check` on pull requests (`.github/workflows/checks.yml`, #8)
- [x] versions and releases by events (Q7): `bump.yml`, `release.yml` (#9)
- [ ] the first bump and release, once #9 is in `development`
- [ ] milestone 1 and its phases as GitHub milestones and issues

## Phase 2: the armored pipe (milestone 1, phase 1 of ROADMAP)

- [ ] libvirt networks `virbr-lab` and `virbr-mgmt` in OpenTofu
- [ ] OpenWrt VM: first boot from `/etc/uci-defaults/`, WireGuard peer, firewall zones, MSS clamping
- [ ] dnsmasq: `*.lab.internal`
- [ ] the kill-switch test: a guest loses the network when `wg0` drops

## Phase 3: the drafts in lowercase readme.md

Each lowercase `readme.md` is the draft of a feature (INQUIRIES, 2026-12-28):
issue → `dev-<MEMBER>/<category>/<title>` → `dev/<MEMBER>` → `development`.

- [x] `scripts/setup/`: install libvirt and OpenTofu, `task setup`, `task setup:check` (#17)
- [ ] `docs/readme.md`: manuals, every concept a collection of steps (#18)
- [ ] `scripts/builders/readme.md`: one folder per image, binary, container or VM (#19)
- [ ] `services/readme.md`: the dev-lab-iac tree of draft 3 mapped onto `services/` (#20)
