# Terminals in the web gate: xterm.js to the lab's machines over SSH

## Why

Sett asked for xterm in the web gate (Q11, changelog phase 4). From a 4 GB Chromebook a
member should get a shell on a lab machine in a browser tab, with the same pinned host keys
and the lab's key as `seiaic-techlab ssh`, and never a shell on the host or on the bastion
where the gate runs (Q15).

## What Changes

- A WebSocket `/v1/terminals/<machine>` in the web gate on the bastion: an SSH session with a
  terminal on the machine, from the bastion over `virbr-lab`, by the remote-command capability
  (pinned host keys, the lab's key).
- The UI's Terminal view (`@xterm/xterm`, its fit addon), taken in shape from Laufeison's
  terminal view, in Vue without JSX.
- Limits: sessions per device, idle time, message size, terminal size; a log of who opened
  which session when, without keystrokes.

## Capabilities

### New Capabilities

- `web-terminals`: A shell on a lab machine in the browser, for a member with a gate session,
  carried by the lab's own SSH.

### Modified Capabilities

- `remote-command`: an interactive session with a terminal, beside single commands.

## Out of scope

A shell on the host or on the bastion itself (never); the serial consoles in the browser (they are root without a
password in `ssh` console mode; a later change if ever, admin only); recording keystrokes;
file transfer.

## Impact

`seiaic_techlab/{gate,remote}.py`, `src/techlab-ui/Terminal/`, `package.json` (`@xterm/xterm`,
`@xterm/addon-fit`), tests and red-team samples, `docs/code/web-gate.md`, AGENTS.md.

Threats it stands against: a shell on the host or the bastion, a hostile page opening a terminal in the
member's name (cross-site WebSocket), escape sequences that attack the browser, floods,
forgotten sessions, keys or keystrokes in logs.
