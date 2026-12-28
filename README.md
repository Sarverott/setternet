# setternet

**An armored development lab on one Linux host, built as code** — the first step of
the setternet, a network of hosts and organizations that share one system.

> [!WARNING]
> **Early prototype, not secured for real use.** The lab works and is tested, but it
> is a development demo: it keeps its own keys unencrypted on disk, lets its DNS out
> past the tunnel unless configured, and was never checked against a real upstream.
> (The serial consoles no longer give a root shell to the host's users: see
> `LAB_CONSOLE_MODE` in [.env.example](.env.example).) Run it only on a machine you trust, behind your own
> firewall. What is and is not protected: [docs/lab/security.md](docs/lab/security.md).

## What it is

One Debian or Ubuntu LTS machine runs a small lab of virtual machines. A gateway VM
sits between the lab and the world: everything the lab sends goes out through one
WireGuard tunnel, to your company's VPN for example, and when the tunnel drops, the lab
has no network at all. That rule is the **kill-switch**, and it is enforced by the shape
of the network, not by discipline.

```
            host (Debian / Ubuntu LTS)
              │ virbr-wan  192.168.150.0/24 (NAT to the host's uplink)
              ▼
        lab-gateway (OpenWrt) ── wg0 ──► upstream (WireGuard)
              │ virbr-lab  10.88.0.0/24 (isolated: no way out but the gateway)
              ▼
        the lab's machines (today: lab-client, a stand-in; later the dev and services VMs)
```

Everything is code: [OpenTofu](https://opentofu.org) declares the networks and VMs on
[libvirt](https://libvirt.org) (KVM/QEMU), the gateway's image is built with OpenWrt's
Image Builder, and [Task](https://taskfile.dev) runs every procedure. A fresh host gets
the lab from one clone.

## Where it stands

| Milestone 1: the armored dev lab | |
| --- | --- |
| Phase 1, the armored pipe: networks, gateway, kill-switch | **done**, checked by `task lab:net-check` |
| Phase 2, the services VM: Podman, Traefik, Gitea, LiteLLM | next |
| Phase 3, the daily cockpit: Parrot OS dev VM, Wiki.js, Excalidraw, Planka | |
| Phase 4, everything rebuilt from code on a fresh host | |

The plan: [docs/devlog/ROADMAP.md](docs/devlog/ROADMAP.md). Why it exists and where it is
going: [docs/devlog/VISION.md](docs/devlog/VISION.md).

## Quick start

```sh
git clone https://github.com/Sarverott/setternet.git && cd setternet
task init MEMBER=<your-name>   # this clone: Python (uv), git hooks
task setup                      # this host: OpenTofu, libvirt (sudo)
task lab:up                     # the lab
task lab:peer                   # a local stand-in for the upstream
task lab:net-check              # the kill-switch, proven
```

Step by step, with what each command does: [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md).
What the host needs: [docs/INSTALLATION.md](docs/INSTALLATION.md).

## Documentation

[docs/README.md](docs/README.md) is the index: the lab (architecture, gateway, checks,
security, troubleshooting), the way of working (issues, branches, versions), and a
[glossary](docs/glossary/README.md) of the project's own words.

## Working on it

Every change starts as an issue and arrives by pull request; versions and releases move
by themselves. Contributors: [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md). AI
agents: [AGENTS.md](AGENTS.md). The project follows the
[Blacksmith Organization System](https://github.com/Sarverott/blacksmith-organization-system) (BOS).

## Licence

[MIT](LICENSE) — https://sett.mit-license.org/

## Notes from the owner

> NOTE: latest concept of usable prototype project is based on brainstorm related to what is currently needed in RedScope Technologies unified technomantic labzone - https://gist.github.com/Sarverott/b01414f250f9fbbf0d1d79e3c7150d62

> TODO: reshaping this project to be proper BOS project that extends capabilities of BOS-based development code crafting stations

> ANSWER: the standard anatomy, the craft loop (`.github/bos.json`) and the devlog are in place (`docs/devlog/TODO.md`, phase 1); what comes next waits for the questions of `docs/devlog/BRAINSTORM.md`

> TODO: optional helpfull will be some notes and ideas how Skriptonus (https://github.com/Sarverott/skriptonus/) can be rebuilded and reshaped to fullfill needs of this topic and picturing that as future combination by `Skriptonus-BOS-Setternet` trio

> ANSWER: the trio as agreed (changelog phase 1, Q4) is in [docs/devlog/VISION.md](docs/devlog/VISION.md): BOS is how we craft, Setternet how places and people connect, Skriptonus how the parts understand each other; setternet stays a single-project proof of concept for now, and the trio is split into phases later
