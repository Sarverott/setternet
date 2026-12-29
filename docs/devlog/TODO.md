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

Planned in `openspec/changes/` (#68, #73, #77), built in this order; each change is one
issue, one branch and one pull request. Done when `ai.lab.internal` answers through the
corporate AI and `git.lab.internal` accepts pushes, through the gates.

- [x] `add-services-vm` (#83, v0.2.7): Debian 13 baked on the host (Q9), checksum pinned, rootless Podman, host key made by the lab, `10.88.0.20` behind the gateway
- [x] `add-bastion` (#86): Alpine (Q15), the lab's entry: the SSH router, consoles through `virbr-ctl`, rsyslog for every machine, NTP, the vault of produced secrets; the minimal dev machine
- [ ] `add-lab-ingress`: the lab CA (name constraints to `lab.internal`), Traefik from a file as a Quadlet unit, listed names in dnsmasq
- [ ] `add-ai-gateway`: LiteLLM at `ai.lab.internal`; OpenAI-, Anthropic-compatible, Ollama and Hugging Face upstreams (Q10), both APIs to clients
- [ ] `add-host-ollama`: the host's Ollama for the services VM through one rule, off by default (Q14)
- [ ] `add-lab-git`: Gitea at `git.lab.internal`, locked before the first request, git over SSH on 2222
- [ ] `add-device-registry`: device names `setternet-<kind><number>`, each with its WireGuard key and certificate, cut off by one command (Q13)
- [ ] `add-ssh-gate`: the bastion's sshd, jumps to the lab machines only, keys per device; the host forwards `127.0.0.1:2200` (WireGuard optional, Q12)
- [ ] `add-web-gate`: on the bastion, the device's certificate and a password (Q13), a Vue UI without JSX; the host forwards `127.0.0.1:8443`
- [ ] `add-web-terminals`: xterm.js to the lab's machines over the lab's SSH, never a shell on the host or the bastion
- [ ] `add-web-desktops`: noVNC to libvirt's VNC on `virbr-ctl` (screens come with phase 3's dev VMs)

## Later

Kept so they are not forgotten.

- [ ] High-level authentication at the gates: TOTP, FIDO2 security keys, WebAuthn passkeys (Q13: "we will be back to it")
- [ ] An encrypted vault disk on the bastion, unlocked at boot (`add-bastion`)
- [ ] The bastion forwards the lab's logs over TLS to `LAB_LOG_FORWARD`, once the lab CA exists (`add-bastion`, `add-lab-ingress`)
- [ ] The read-only lab API on `10.77.0.1:8750` for the bastion, its token in the vault (`add-bastion`)
- [ ] `seiaic-techlab` on the bastion, in place of the `lab-console` script (with the gates)
- [ ] LiteLLM's database: virtual keys per client, budgets (`add-ai-gateway`)
- [ ] Gitea Actions and its runner (`add-lab-git`)
- [ ] The docs as an Astro site (Q11)
