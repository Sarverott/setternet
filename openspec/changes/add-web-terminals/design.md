# Design: terminals in the web gate

## Context

`seiaic_techlab.remote` already opens pinned, key-only SSH sessions to the lab's machines
(targets `gateway`, `client`, `services`). The web gate (change `add-web-gate`) runs on the
bastion (`add-bastion`), which sits on `virbr-lab` and reaches the machines directly.

```mermaid
flowchart LR
    xterm["xterm.js in the UI"]
    ws["WebSocket /v1/terminals/services<br/>session cookie, Origin checked"]
    remote["remote-command<br/>pinned host key, lab key"]
    m["lab-services<br/>a shell for lab"]
    xterm --- ws
    ws --- remote
    remote ---|"SSH from the bastion over virbr-lab"| m
```

## Decisions

### Only the lab's targets, only over SSH

`<machine>` must be a name of `remote.targets` (checked by `guard.name` and then looked up);
anything else is 404 (the bastion is not a target of the gate). The session is a paramiko
channel with a pty (`xterm-256color`) as the target's user; the lab's key it uses is the
gate user's copy in the vault. The gate has no code that starts a local process for a terminal.

*Not taken:* Laufeison's local shell bridge and its terminals list with passwords. A web
page that opens a shell on the host would make the host's user the prize of every bug in
the gate.

### The WebSocket checks what the page cannot fake

The upgrade request must carry the gate's session cookie, `Origin` equal to the gate's own
origin, and a one-time ticket (from `POST /v1/terminals/<machine>/ticket`, CSRF-checked, valid
30 s). Browsers send cookies with WebSocket upgrades from any origin, so the `Origin` check
and the ticket are what stop a hostile page from opening a terminal in the member's name.

### Messages: bytes in, bytes out, one small control message

Binary frames carry terminal data both ways. Text frames carry one JSON control message:
`{"resize": [cols, rows]}`, cols 1-500, rows 1-200; anything else closes the socket. A frame
over 64 KiB closes the socket. Output is passed as bytes; xterm.js renders it. xterm.js
answers no query that would write data back into the shell on its own beyond the standard
terminal reports, and the UI turns off the features that reach the browser (OSC 52
clipboard writes, links opened without a click).

### Limits and the log

Two terminals per device, 15 min without input closes a terminal, the gate session's end
closes all of them. Each open and close is logged (time, device name, machine, bytes each
way, how it ended). Keystrokes and output are never logged: they carry passwords.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a shell on the host or the bastion | the terminal route | no local process code; targets of `remote` only, the bastion excluded |
| a hostile page opens a terminal (cross-site WebSocket hijacking) | the upgrade | `Origin` checked, one-time ticket from a CSRF-checked request |
| a machine name that is a path or an option | `<machine>` | `guard.name`, then lookup in the targets |
| escape sequences attacking the browser | output | xterm.js renders, OSC 52 and automatic links off; the UI writes nothing of the output into the DOM as HTML |
| a flood or huge frames | frames | 64 KiB cap per frame; resize bounds; anything else closes |
| forgotten sessions | time | 15 min idle, the gate session's end, two per device |
| secrets in logs | the log | metadata only, no keystrokes, no output |
| an impostor machine | SSH | pinned host keys (remote-command) |

## Risks

- Anyone holding a gate session holds a shell on the lab's machines as `lab`. That is the
  point of the feature; the two factors of the gate are its lock.
