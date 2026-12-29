# VISION

Why setternet exists and where it is going, from the owner's words
(changelog phase 1, Q4). The far future is written here so the near steps
point the right way. Work stays at the short scale (ROADMAP milestone 1).

## The trio

Three projects, one system. Each answers a different question.

| Project | Answers | What it is |
| ------- | ------- | ---------- |
| **BOS** (Blacksmith Organization System) | *how we craft* | the unified workstation crafting environment: the way we code, the standard dev things and toolset, the workshop as an optimized and organized space of productive creation; the repository rules, workflows and their automation that every project follows, this one included |
| **Setternet** | *how places and people connect* | universal management of technomantic office zones: identity (LDAP), connectivity (VPN, DNS, proxies like Traefik, SSH tunnels), routing and networking, infrastructure as code, orchestration, a ledger (Cosmos SDK), storage (IPFS), datasets, libraries, scattered knowledge. Like Active Directory and GPO of Windows-based management, or cloud-managed corporate solutions, but built for a **federation of cooperative entities and groups** that share ideas and aim at one goal together |
| **Skriptonus** | *how the parts understand each other* | logic structures and the control of processes, virtual machines and containers: the way every item of one system handles and interprets the others |

## The lore is part of the design

Skriptonus names things in the language of technomancy: tools and devices
are **artefacts** and **places**; services and containers are **demonic
entities**; human users and AI agents are **people**, because wherever life
emerges from, *cogito ergo sum*. Dark chants, demonic names and mystical
readings are not decoration: a consistent storyline keeps contexts
reinforced, so LLM agents stay on track when they resonate with the vibe of
technomantic philosophy: the physics of the void, Inceptorium Apokryf, the
Empire of the undead cosmos that remains alive while any life form remains in
the void, the fairytales of it told at night to children across a thousand
stars of people scattered from Earth, sharing one dark but beautiful universe.

The farthest horizon: a civilisation at Kardashev's level 3.

## Now: a proof of concept in one project

Setternet starts as a minimal **single-project proof of concept** that is
itself an ordinary BOS repository. Its first milestone is the smallest thing
that is already a zone: **one armored development lab on one host**, as code
(ROADMAP milestone 1). The host is the first place of the setternet, its VMs
the first entities, its WireGuard link the first road to another zone (the
corporate one).

### Why milestone 1 is "a dev lab"

The name is deliberate. Earlier attempts at the setternet grew messy, so the
idea was started again from a blank page: *what is needed*, and the *shortest
approachable and useful stack*, asked of an assistant that did not know the
project's history (Google Search AI mode, draft 3). What came back is a plain,
practical lab, and that is the point: the setternet meaning is added once
something works, not pushed into it early (Sett, changelog phase 1).

## Principles

- **Kaizen.** Small steps, each with its "done when"; concept and
  architecture before code; nothing joins the stack before a question about
  it is answered.
- **Open source without licence friction.** Every part can be used at work
  and in the open (the gist's research: Podman over Docker Desktop, Logseq
  over Obsidian, OpenWrt, libvirt, OpenTofu).
- **Everything as code.** A fresh host gets the whole lab from one clone;
  Taskfile + uv Python + OpenTofu.
- **Armored by structure.** Isolation comes from the topology (a kill-switch
  gateway, a management link with no route out), not from discipline.
- **Big rewrites are expected.** The future list will be split into phases
  later, here and in the other two projects of the trio.
