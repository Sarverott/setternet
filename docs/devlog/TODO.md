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
- [x] the way of an issue, from `dev-<MEMBER>/<category>/<title>` through `dev/<MEMBER>` into `development`: `scripts/devtools/flow.py`, feeders in `bos.json`, issue templates, `task github:labels`
- [ ] the four labels on GitHub (`task github:labels`, owner's move)
- [ ] branches `dev/Sarverott`, `revision`, `testing`, `releasing`, `rejection` on GitHub (owner's move)
- [x] CI: `task check` and `cz check` on pull requests (`.github/workflows/checks.yml`, #8)
- [x] versions and releases by events (Q7): `bump.yml`, `release.yml` (#9)
- [ ] the first bump and release, once #9 is in `development`
- [ ] milestone 1 and its phases as GitHub milestones and issues

## Phase 2: the armored pipe (milestone 1, phase 1 of ROADMAP)

- [x] libvirt networks `virbr-wan`, `virbr-lab` and `virbr-mgmt`, the pool, in OpenTofu (`services/network/`, #10)
- [x] OpenWrt VM: first boot from `/etc/uci-defaults/` baked by the Image Builder, WireGuard peer, firewall zones, MSS clamping (#10)
- [x] dnsmasq: the domain `lab.internal` (the wildcard to the services VM comes with phase 2 of ROADMAP)
- [x] the kill-switch test: `task lab:net-check` from lab-client, against the local test peer (`task lab:peer`) (#10)
- [ ] DNS through the tunnel by default: without `LAB_WG_DNS` the gateway still asks its WAN for names
- [ ] the real upstream: the owner's WireGuard settings in `.env`, `task lab:net-check` with `LAB_WG_PROBE`

## Phase 3: the drafts in lowercase readme.md

Each lowercase `readme.md` is the draft of a feature (INQUIRIES, 2026-12-28):
an issue, its branch `dev-<MEMBER>/<category>/<title>`, then `dev/<MEMBER>`, then `development`.

- [x] `scripts/setup/`: install libvirt and OpenTofu, `task setup`, `task setup:check` (#17)
- [x] `docs/readme.md`: manuals, every concept a collection of steps (#18): `docs/README.md`, GETTING_STARTED, INSTALLATION, `lab/`, `workflow/`, `glossary/`
- [ ] `scripts/builders/readme.md`: one folder per image, binary, container or VM (#19)
- [ ] `services/readme.md`: the dev-lab-iac tree of draft 3 mapped onto `services/` (#20)

## Phase 4: the services VM (milestone 1, phase 2 of ROADMAP)

Planned in `openspec/changes/` (#68, #73), built in this order; each change is one issue, one
branch and one pull request. Done when `ai.lab.internal` answers through the corporate AI
and `git.lab.internal` accepts pushes.

- [ ] `add-services-vm`: Debian 13 baked on the host, checksum pinned, rootless Podman, host key made by the lab, `10.88.0.20` behind the gateway
- [ ] `add-lab-ingress`: the lab CA (name constraints to `lab.internal`), Traefik from a file as a Quadlet unit, listed names in dnsmasq, `ssh forward` on the host's loopback
- [ ] `add-ai-gateway`: LiteLLM at `ai.lab.internal`, generated config, the upstream key as a Podman secret, the lab CA in `seiaic-techlab ai`
- [ ] `add-lab-git`: Gitea at `git.lab.internal`, locked before the first request, git over SSH on 2222

The two gates, the lab's only open ports (Q11, changelog phase 4):

- [ ] `add-ssh-gate`: a second sshd on the host, keys only, jumps to the gateway only, no shell
- [ ] `add-web-gate`: the lab API and a Vue UI (no JSX) over HTTPS, a device certificate and a TOTP code
- [ ] `add-web-terminals`: xterm.js to the lab's machines over the lab's SSH, never a shell on the host
- [ ] `add-web-desktops`: noVNC to libvirt's VNC on the host's loopback (screens come with phase 3's dev VMs)
