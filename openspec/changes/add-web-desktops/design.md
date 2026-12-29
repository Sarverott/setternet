# Design: desktops in the web gate

## Context

libvirt can give each machine a VNC server for its screen, run by QEMU on the host. noVNC
is a VNC client in the browser that speaks over a WebSocket.

```mermaid
flowchart LR
    novnc["noVNC in the UI"]
    ws["WebSocket /v1/desktops/dev on the bastion<br/>session cookie, Origin, ticket"]
    vnc["QEMU's VNC on the host<br/>10.77.0.1, port from the host's API"]
    novnc --- ws
    ws --- vnc
```

## Decisions

### VNC on the control network only, the gate is the only way to it

Every `graphics` block in OpenTofu sets `listen` to `10.77.0.1` (the host on `virbr-ctl`, where
only the bastion lives) and autoport. A test reads the OpenTofu files and fails on any other
address. QEMU's VNC password (8 characters, DES) is not relied on; the two-member network and
the gate are the locks.

*Not taken:* `127.0.0.1`, the first plan. The gate runs on the bastion (Q15), which cannot
reach the host's loopback.

*Not taken:* websockify as a separate program. It would be one more listening process
whose target can be set by its command line; the gate's own bridge knows only libvirt's
answer for a `lab-*` machine.

### The bridge finds the port, the request does not name it

`<machine>` is checked by `guard.name` and must be a `lab-*` domain; the gate asks the host's
API (`/v1/machines/<name>/display`, read-only, from `virsh domdisplay`) for its VNC address and
accepts only `10.77.0.1` with a port of 5900 or above. The request never carries a port or an
address.

### The same WebSocket checks as terminals

Session cookie, the gate's own `Origin`, a one-time ticket (30 s); frames bounded; one desktop
per machine per device; the gate session's end closes it; open and close are logged.

### noVNC as a package, its options closed

`@novnc/novnc` pinned in the lockfile, imported as a module; clipboard sync off, view-only
off by default and available as a toggle. Its files come from the gate.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| VNC reached from the network | QEMU | `listen 10.77.0.1` (two members on that network) checked by a test of the OpenTofu files |
| the bridge used to reach any port of the host or the lab | `<machine>` | no port or address in the request; `lab-*` only; the answer must be `10.77.0.1`, port 5900 or above |
| a hostile page opens a desktop | the upgrade | `Origin`, one-time ticket, session cookie |
| a flood | frames | size caps; one desktop per machine per device |
| the clipboard leaks between machine and device | noVNC | clipboard sync off |

## Risks

- Until phase 3 brings a machine with a screen, the bridge is tested against a fake VNC
  server; the view lists no desktops.
