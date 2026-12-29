# Tasks

## 1. Screens on the control network

- [ ] 1.1 OpenTofu: `graphics` with `listen 10.77.0.1` for machines with a screen; a test of the OpenTofu files refuses any other address
- [ ] 1.2 The host's API: `/v1/machines/<name>/display` (read-only, `lab-*` only)

## 2. The bridge

- [ ] 2.1 The gate: ticket, WebSocket `/v1/desktops/<machine>`, the port from the host's API (`10.77.0.1`, 5900 or above), limits, the log

## 3. The UI

- [ ] 3.1 `src/techlab-ui/Desktop/`: noVNC, clipboard off, view-only toggle

## 4. Verification

- [ ] 4.1 Red-team samples: a machine `gateway; id`, `../x`, a non-`lab-*` domain; the API answering `0.0.0.0:5900`, `10.88.0.20:5900` or port 22; an upgrade without ticket or from another `Origin`; a `graphics` block listening on `0.0.0.0` in OpenTofu
- [ ] 4.2 With a fake VNC server: the bridge carries bytes both ways; on the lab, once a machine has a screen (phase 3), its desktop shows in the browser
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/code/web-gate.md` (desktops), AGENTS.md
