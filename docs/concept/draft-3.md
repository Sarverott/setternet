# Draft 3, read as a plan

The milestone comes from one research conversation (the gist "SETTERNET zone - draft 3",
kept word for word in
[scrapnote-1798444167313.CONCEPT-DRAFT3.md](../devlog/scrapnote-1798444167313.CONCEPT-DRAFT3.md)).
This page sorts what it says into decisions, parts and order. The scrapnote stays as written;
this page is where its ideas are kept up to date.

## The conversation in five turns

| Turn | The owner asked | What was settled |
| ---- | --------------- | ---------------- |
| 1 | May a company developer use VirtualBox in a work lab? | The base package is fine, the Extension Pack is not for business; on Linux, KVM/QEMU and libvirt avoid the question |
| 2 | A VyOS router to the corporate WireGuard, a Parrot OS dev station, a small server with Excalidraw and a kanban | The shape of the lab: a gateway VM, a dev VM, a services VM, one isolated network behind the gateway |
| 3 | Podman, OpenWrt instead of VyOS, one infrastructure-as-code repository with Task, uv, Python and Traefik | OpenWrt carries the gateway and WireGuard in one VM; Podman replaces Docker in the lab |
| 4 | Gitea, gh, ChromiumOS, OpenCode with a LiteLLM proxy to the company's AI, Blender, VSCodium, Obsidian, Wiki.js; small steps, architecture first | The services list; Logseq replaces Obsidian (licence); Kaizen: one phase at a time |
| 5 | libvirt with OpenTofu; the dev VM in two modes; a second network card between host and dev VM | libvirt + OpenTofu; the cockpit's two modes; `virbr-mgmt`, used only when the host allows |

## Principles

1. **Small steps (Kaizen).** One phase is built, checked and closed before the next.
2. **Architecture before code.** A part is planned (here, in `openspec/`) before it is built.
3. **No licence friction.** Only open-source parts that a company may run without a paid licence.
4. **One repository.** The whole lab is code here: OpenTofu for machines, Task for procedures,
   Python (uv) for control.
5. **The shape protects.** The lab's only way out is the tunnel; no script watches it.

## The parts

| Part | Its role | Where it runs | Phase | State |
| ---- | -------- | ------------- | ----- | ----- |
| KVM/QEMU + libvirt | the hypervisor | host | 1 | done |
| OpenTofu (`dmacvicar/libvirt`) | machines and networks as code | host | 1 | done |
| OpenWrt + WireGuard + dnsmasq | the gateway, the tunnel, `*.lab.internal` | VM 1 | 1 | done |
| Debian + Podman + Traefik | the services VM and its router | VM 3 | 2 | planned |
| LiteLLM | one AI endpoint for the lab, to the company's models or a local Ollama | VM 3 | 2 | planned |
| Gitea + runner | the lab's git server, mirrored to GitHub | VM 3 | 2 | planned |
| Wiki.js, Excalidraw, Planka | documents, drawings, kanban | VM 3 | 3 | planned |
| Parrot OS | the dev VM: VSCodium, OpenCode, gh | VM 2 | 3 | planned |
| Logseq | notes, on the host and in the full-GUI dev VM | host, VM 2 | 3 | planned |
| ChromiumOS, Windows | test guests, made only when needed | VM | 4 | later |
| Blender | the GPU's work | host | any | outside the lab |

## The cockpit's two modes

| Mode | When | How the dev VM is used |
| ---- | ---- | ---------------------- |
| light | at the host, in person | SSH from the host's own desktop; the dev VM runs no desktop |
| full | travelling, with a 4 GB Chromebook | noVNC and xterm in the browser, over the Chromebook's WireGuard to the host (Q2) |

In both modes the dev VM may act on the host only through `virbr-mgmt`, and only when a
user of the host with sudo allows it.

## The control plane: seiaic-techlab

Draft 3 asks for "Python scripts" that close the lab into one repository. They grow into
[seiaic-techlab](../glossary/seiaic-techlab.md), the Python control of the lab. Each of its
parts is planned in `openspec/changes/` before it is built.

```mermaid
flowchart LR
    member["a member, or an AI agent"]
    subgraph host["host"]
        cli["seiaic-techlab<br/>command line"]
        api["lab API<br/>FastAPI, 127.0.0.1, token"]
        mcp["MCP server<br/>read-only tools by default"]
        libvirt["libvirt + OpenTofu"]
    end
    subgraph lab["the lab"]
        gateway["lab-gateway"]
        services["services VM<br/>Podman, LiteLLM"]
        dev["dev VM"]
    end
    member --> cli
    member --> api
    member --> mcp
    cli --> libvirt
    api --> libvirt
    cli -->|"SSH, keys only, known host keys"| gateway
    cli -->|"SSH"| services
    cli -->|"SSH through virbr-mgmt"| dev
```

| Part of seiaic-techlab | Library | What it does | State |
| ---------------------- | ------- | ------------ | ----- |
| `ssh` | paramiko | commands on the lab's machines: keys only, host keys pinned, no shell strings | built, tried on the lab |
| `api` | FastAPI (OpenAPI) | the lab's state over HTTP, read-only, on the loopback, with a token | built, tried on the lab |
| `containers` | the `podman` command | containers by a closed spec, hardened, every part checked | built, tried with Docker |
| `ai` | httpx | an OpenAI-compatible endpoint (LiteLLM, Ollama), only to allowed hosts | built, tried against Ollama without a model |
| `mcp` | MCP Python SDK | the lab's tools for AI agents, read-only unless allowed | built, tried over stdio |
| `browser` | Puppeteer (Node) | a headless Chromium for the lab's own web pages | built, tried with Chromium |
| `android` | adb-shell (pure Python) | Android devices and emulators over ADB, with the lab's own key | built, tested with fakes only |

Actions over the API (start, stop, run), LiteLLM and Podman on the services VM, and the
dev VM come with phase 2 and 3.
