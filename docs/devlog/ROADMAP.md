# ROADMAP

## Milestone 1 (now): the armored dev lab — the MVP

Source: the gist "SETTERNET zone - draft 3"
(https://gist.github.com/Sarverott/b01414f250f9fbbf0d1d79e3c7150d62), a
research conversation exported with [Save-My-Chat](https://radiokociamuzyka.github.io/save-my-chat/)
(`radiokociamuzyka/save-my-chat`), 2026-12-28. Small steps (Kaizen),
architecture before code, only open-source parts free of licence friction.

One Debian LTS / Ubuntu LTS host (12 cores, 32 GB RAM, a strong GPU) runs the
lab as code: **KVM/QEMU + libvirt**, VMs and networks declared with
**OpenTofu** (`dmacvicar/libvirt`) and **cloud-init**, runtime operations in
**Taskfile + uv Python scripts**.

```
                 [ Ubuntu / Debian LTS host ]  Blender (GPU), host-access user
                    │ NAT / WAN              │ virbr-mgmt 10.99.0.0/24 (host <-> dev VM only)
                    ▼                        │
        VM 1: OpenWrt gateway (256 MB)       │
          wg0 -> corporate WireGuard         │
          dnsmasq *.lab.internal             │
                    │ virbr-lab 10.88.0.0/24 (behind the gateway's kill-switch)
          ┌─────────┴──────────┐             │
          ▼                    ▼             ▼
  VM 3: Debian + Podman    VM 2: Parrot OS dev VM
   Traefik, Gitea+runner,    eth0 lab (default route via OpenWrt)
   LiteLLM, Wiki.js,         eth1 mgmt (no gateway; host actions only when the host allows)
   Excalidraw, Planka        VSCodium, OpenCode, gh; headless SSH or noVNC/xterm GUI
```

[VISION.md](VISION.md) says why; this file says in which order.

| Phase | What | Done when |
| ----- | ---- | --------- |
| 1 ✓ | **The armored pipe**: libvirt networks + OpenWrt VM with WireGuard and dnsmasq | a guest behind OpenWrt reaches a corporate IP through WireGuard, and loses the network when the tunnel drops |
| 2 | **Services VM**: Debian minimal + Podman + Traefik, then LiteLLM and Gitea | `ai.lab.internal` answers through the corporate AI, `git.lab.internal` accepts pushes |
| 3 | **Daily cockpit**: Parrot OS (VSCodium, gh, OpenCode → LiteLLM), dual-NIC, both modes (SSH at desk, noVNC from a 4 GB Chromebook); Wiki.js, Excalidraw, Planka, Logseq | a whole coding and documenting day inside the isolated network |
| 4 | **Everything as code**: phases 1-3 rebuilt by `task lab:up` from zero; test guests (ChromiumOS, Windows) on demand | a fresh host gets the whole lab from one clone |

Decided in the conversation: libvirt + OpenTofu instead of VirtualBox;
OpenWrt instead of VyOS (gateway and WireGuard in one VM; `apk` since 25.12);
Podman instead of Docker; Logseq instead of Obsidian (its licence); Blender on
the host. Settled after it (changelog phase 1): the Chromebook reaches the host by
WireGuard (Q2); Logseq lives on the host and in the full-GUI Parrot OS VM (Q3).

## Later: the setternet beyond one host

The earlier scrapnotes in this directory are plans for after the MVP:
`scrapnote-1792097279726.rawdraft-1.md` (layers core / nodeclient / towerhost /
gateway, the list of protocols), `scrapnote-1792106913175.old-wiki-index.md`
(federation of organizations: Matrix, NATS, Cosmos SDK, identity standards),
`scrapnote-1792190085606.drafting-picture-in-go.md` (Go, Cosmos SDK + Ignite,
gh/docker/kubernetes/ollama extensions), and the glossary's three scales
(host → zone → federation). Where the trio BOS-Setternet-Skriptonus is going:
[VISION.md](VISION.md).
