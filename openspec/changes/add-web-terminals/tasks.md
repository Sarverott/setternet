# Tasks

## 1. The bridge

- [ ] 1.1 `seiaic_techlab.remote`: an interactive session with a pty, bounded by idle time
- [ ] 1.2 The gate: `POST /v1/terminals/<machine>/ticket`, the WebSocket `/v1/terminals/<machine>`, its frames and limits, the log

## 2. The UI

- [ ] 2.1 `src/techlab-ui/Terminal/`: xterm.js with the fit addon, OSC 52 and automatic links off; the machine picked from the Machines view

## 3. Verification

- [ ] 3.1 Red-team samples: an upgrade without the ticket, with another `Origin`, with a used ticket; a machine `../x`, `--help`, `host`, `local`, `bastion`; a frame of 1 MiB; a resize of `[0, 0]`, `[99999, 1]`, a string; a third terminal from one device; output carrying OSC 52 and a hyperlink escape; the log searched for a typed secret
- [ ] 3.2 On the lab: a terminal to `lab-services` from the browser runs `id` and `top`, resizes with the window, closes after 15 min idle
- [ ] 3.3 `task check` passes
- [ ] 3.4 Docs: `docs/code/web-gate.md` (terminals), AGENTS.md
