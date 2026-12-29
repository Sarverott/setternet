# Desktops in the web gate: noVNC to the lab's machines' screens

## Why

Sett asked for noVNC in the web gate (Q11, changelog phase 4); the roadmap's phase 3 needs
the full dev VM's desktop on a 4 GB Chromebook. libvirt already draws every machine's screen
over VNC on the host; the gate carries it to the browser.

## What Changes

- The lab's machines that have a screen get VNC on the host's loopback only (`listen
  127.0.0.1`, port chosen by libvirt), in OpenTofu.
- A WebSocket `/v1/desktops/<machine>` in the web gate that bridges to that machine's VNC
  port (found by `virsh domdisplay`), for `lab-*` machines only.
- The UI's Desktop view with noVNC (`@novnc/novnc`), in Vue without JSX.

## Capabilities

### New Capabilities

- `web-desktops`: A lab machine's screen in the browser, for a member with a gate session,
  carried from libvirt's VNC on the host's loopback.

### Modified Capabilities

None.

## Out of scope

The dev VMs themselves (phase 3; until then, no lab machine has a screen and the view says
so); sound; clipboard sync (later, explicit); file transfer; SPICE.

## Impact

`services/network/main.tf` and later VMs (`graphics` on the loopback), `seiaic_techlab/gate.py`,
`src/techlab-ui/Desktop/`, `package.json` (`@novnc/novnc`), tests and red-team samples,
`docs/code/web-gate.md`, AGENTS.md.

Threats it stands against: VNC reachable from the network, a bridge to any port of the host,
a hostile page opening a desktop, floods.
