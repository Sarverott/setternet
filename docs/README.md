# Documentation of setternet

Keep ideas simple: every concept here is a collection of steps, and every step can be
done, checked and seen done. Start at the top; go deeper only when you need to.

## Start here

| Page | For |
| ---- | --- |
| [GETTING_STARTED.md](GETTING_STARTED.md) | the first run: from a clone to a lab that proves its kill-switch |
| [INSTALLATION.md](INSTALLATION.md) | what the host needs, what `task setup` installs, and how to check it |

## The concept

| Page | What it explains |
| ---- | ---------------- |
| [concept/draft-3.md](concept/draft-3.md) | the research conversation behind milestone 1, read as decisions, parts and order; the control plane seiaic-techlab |

## The lab

| Page | What it explains |
| ---- | ---------------- |
| [lab/architecture.md](lab/architecture.md) | the machines, the three networks, their addresses, and why the shape is the protection |
| [lab/gateway.md](lab/gateway.md) | lab-gateway: its image, its first boot, its zones, and the settings to point it at a real upstream |
| [lab/bastion.md](lab/bastion.md) | lab-bastion: the lab's entry; SSH through it, logs by sender, time, the vault, consoles in mode bastion |
| [lab/services-vm.md](lab/services-vm.md) | lab-services: Debian with rootless Podman, its checked image and seed, its pinned host key |
| [lab/checks.md](lab/checks.md) | `task lab:net-check`: every probe, and what a failure means |
| [lab/security.md](lab/security.md) | **what is protected and what is not yet** — read before running it anywhere that matters |
| [lab/troubleshooting.md](lab/troubleshooting.md) | problems already met, their signs and their fixes |

## The code

| Page | What it explains |
| ---- | ---------------- |
| [code/blue-team.md](code/blue-team.md) | how the code defends itself: the shared checks, the red team's samples, the scans |
| [code/remote-commands.md](code/remote-commands.md) | `seiaic-techlab ssh`: commands on the lab's machines with pinned host keys |
| [code/lab-api.md](code/lab-api.md) | the lab API: endpoints, token, its defences; [api/openapi.json](api/openapi.json) |
| [code/containers.md](code/containers.md) | `seiaic-techlab containers`: Podman with checked names, images, ports, mounts, and no way to own the host |
| [code/ai-bridge.md](code/ai-bridge.md) | `seiaic-techlab ai`: Ollama and LiteLLM through one client with an SSRF guard |
| [code/mcp.md](code/mcp.md) | `seiaic-techlab mcp serve`: the lab's tools for AI agents, read-only unless allowed |
| [code/browser.md](code/browser.md) | a headless Chromium (Puppeteer) for the lab's own pages, every request checked |
| [code/android.md](code/android.md) | `seiaic-techlab android`: Android devices over ADB in pure Python, private addresses only |
| [code/layout.md](code/layout.md) | seiaic-techlab (the Python control of the lab) and the core in C and Rust: where, how to build and test |

## The way of working

| Page | What it explains |
| ---- | ---------------- |
| [workflow/issues-branches-prs.md](workflow/issues-branches-prs.md) | one issue, one branch, one pull request; and the branches of the members |
| [workflow/versioning-and-releases.md](workflow/versioning-and-releases.md) | where the version lives, what moves it, and how a release is made |
| [workflow/planning.md](workflow/planning.md) | how a part is planned before it is built: OpenSpec's specs, changes and archive |
| [workflow/writing-docs.md](workflow/writing-docs.md) | the rules of the docs: no arrows or character drawings, Mermaid for pictures, links that resolve |
| [workflow/devlog.md](workflow/devlog.md) | how plans, questions and the owner's decisions are kept |

## Knowledge

- [almanac/](almanac/README.md) — what was learnt the hard way: a case per problem met,
  with why it happened and what to do, and the topics they belong to.
- [glossary/](glossary/README.md) — the project's own words (zone, kill-switch, member,
  scrapnote, station...), one page each.

## Kept elsewhere in docs/

| Directory | What it holds |
| --------- | ------------- |
| [devlog/](devlog/README.md) | the plan and the talk: VISION, ROADMAP, TODO, BRAINSTORM, ORDERS, INQUIRIES, scrapnotes |
| [changelog/](changelog/) | the owner's words per phase, word for word, with each decision |
| [.agents/](.agents/NOTES.md) | what agents found and what they did not verify (written by agents, read by people) |
