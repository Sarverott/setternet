# Tasks

## 1. Screens on the loopback

- [ ] 1.1 OpenTofu: `graphics` with `listen 127.0.0.1` for machines with a screen; a test of the OpenTofu files refuses any other address

## 2. The bridge

- [ ] 2.1 The gate: ticket, WebSocket `/v1/desktops/<machine>`, the port from `virsh domdisplay` (loopback, 5900 or above), limits, the log

## 3. The UI

- [ ] 3.1 `src/techlab-ui/Desktop/`: noVNC, clipboard off, view-only toggle

## 4. Verification

- [ ] 4.1 Red-team samples: a machine `gateway; id`, `../x`, a non-`lab-*` domain; libvirt answering `0.0.0.0:5900` or port 22; an upgrade without ticket or from another `Origin`; a `graphics` block listening on `0.0.0.0` in OpenTofu
- [ ] 4.2 With a fake VNC server: the bridge carries bytes both ways; on the lab, once a machine has a screen (phase 3), its desktop shows in the browser
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/code/web-gate.md` (desktops), AGENTS.md
