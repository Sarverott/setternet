# Glossary

The project's own words, one page each. Words of BOS itself (workshop, forge, archive,
sarcophag...) are explained in the BOS glossary:
`bos-skillset/docs/glossary/` (https://github.com/Sarverott/blacksmith-organization-system).

## The idea

| Word | In one line |
| ---- | ----------- |
| [Setternet](setternet.md) | The network of BOS hosts of one owner, and of zones of organizations that trust each other: identity, connectivity, routing, storage and shared knowledge, managed as one system. |
| [Zone](zone.md) | One organization's part of the setternet: its hosts, its members, its domains, with its own identity provider granting privileges. |
| [The trio: BOS, Setternet, Skriptonus](trio.md) | Three projects meant to become one system: **BOS** (how we craft), **Setternet** (how places and people connect), **Skriptonus** (how the parts understand each other: logic structures and control of processes, VMs and containers). |
| [BOS (Blacksmith Organization System)](bos.md) | The way of crafting code that every project of the workshop follows: the workshop's areas (forge, archive, craftbook, devarmory), the standard anatomy of a project, the craft loop of branches, and the tools that check them (`bos`). |
| [Technomancy (the lore)](technomancy.md) | The storyline the projects share: tools and devices are *artefacts* and *places*, services and containers are *demonic entities*, people and AI agents are *people* (cogito ergo sum). |

## The lab

| Word | In one line |
| ---- | ----------- |
| [Lab (the armored dev lab)](lab.md) | Milestone 1, the MVP: one Debian/Ubuntu LTS host running, as code, a gateway, a services VM and a dev VM, whose only way out is one WireGuard tunnel. |
| [Armored pipe](armored-pipe.md) | Phase 1 of the lab: the networks, the gateway and the tunnel, with the [kill-switch](kill-switch.md) proven. |
| [Kill-switch](kill-switch.md) | The rule that the lab has no network at all when its tunnel is down. |
| [lab-gateway](lab-gateway.md) | The lab's router: an OpenWrt VM between `virbr-lab` and `virbr-wan`, and the end of the WireGuard tunnel. |
| [lab-services](lab-services.md) | The lab's services VM: Debian 13 with rootless Podman on `virbr-lab` at 10.88.0.20, behind the gateway's kill-switch. |
| [lab-bastion](lab-bastion.md) | The lab's entry: Alpine on `virbr-lab` (10.88.0.10) and `virbr-ctl` (10.77.0.10); SSH router, logs, time, vault. |
| [lab-client](lab-client.md) | A small OpenWrt VM on `virbr-lab` at 10.88.0.50 that stands where the dev VM will stand, so the checks can look at the lab from inside. |
| [Test peer](test-peer.md) | A container on the host (alpine + wireguard-tools) that plays the [upstream](upstream.md) while the lab is checked: 10.200.0.1 in the tunnel, listening on 192.168.150.1:51820. |
| [Upstream](upstream.md) | The WireGuard server at the other end of the lab's tunnel: the only place the lab's traffic may go. |
| [virbr-wan, virbr-lab, virbr-mgmt](lab-networks.md) | The lab's three libvirt networks: **wan** (192.168.150.0/24, NAT, only the gateway is on it), **lab** (10.88.0.0/24, isolated, the gateway is its router), **mgmt** (10.99.0.0/24, isolated, the host and later the dev VM). |
| [Blue team, red team](blue-team.md) | The defence written into the code (shared checks, scans) and the hostile samples in `tests/redteam/` that attack it on purpose. |
| [The core](core.md) | The C and Rust part in `src/setternet/`: one static library with a C ABI, built by CMake and cargo from the root. |
| [seiaic-techlab](seiaic-techlab.md) | The Python control of the lab (`src/seiaic-techlab/`, package `seiaic_techlab`): inspect, create, adjust, destroy. |

## The way of working

| Word | In one line |
| ---- | ----------- |
| [Member](member.md) | A person or an AI listed in `.github/AUTHORS`. |
| [Member branch: `dev/<MEMBER>`](member-branch.md) | Each member's own branch, made from `development`, where the member's issue branches land, and which lands in `development` by pull request. |
| [Issue branch: `dev-<MEMBER>/<category>/<title>`](issue-branch.md) | The branch of one issue, made from its member's branch, with one commit per change, merged back into `dev/<MEMBER>` by one pull request. |
| [Craft loop and stations](craft-loop.md) | BOS's cycle of long-lived branches, the *stations*, in order: `master` (the canon), `development`, `revision`, `testing`, `releasing`, and back to `master`, with `rejection` as the way back. |
| [Milestone and phase](milestone-and-phase.md) | A **milestone** is a large goal (milestone 1: the lab); closing one on GitHub raises the major version. |
| [Lean](lean.md) | In BRAINSTORM.md, what the asking member would choose, written under each question `Q<n>`, so the owner can answer with a word. |

## Notes and names

| Word | In one line |
| ---- | ----------- |
| [Scrapnote](scrapnote.md) | A note or draft not yet sorted into a document, named `scrapnote-<UNIXUSAT>.<name>.md`, kept as written. |
| [UNIXUSAT](unixusat.md) | A moment as Unix time in milliseconds, e.g. |
