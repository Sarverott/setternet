# The SSH gate: the developers' and admins' way into the lab

## Why

Sett decided (Q11, changelog phase 4) that the lab is one compound with two gates and no
other open ports: the web gate, and an SSH gate for developers and admins. The gates run
on the bastion (Q15) and are reached on the host's `127.0.0.1` by default, the host's
WireGuard address as an option (Q12); SSH keys are the way in for now (Q13).

## What Changes

- The bastion's sshd is the SSH gate: the account `gate-ssh` has no shell and may only jump
  to the lab machines' SSH ports.
- The host carries the gate to its own addresses: `seiaic-techlab gate forward` listens on
  `127.0.0.1:2200` (and on the host's WireGuard address when `LAB_GATE_WIREGUARD=1`) and passes
  each connection to `10.77.0.10:22` over `virbr-ctl`. A user process, no sudo.
- The way in: `ssh -J gate-ssh@<host>:2200 lab@10.88.0.20`. The gate checks the member's key,
  the machine checks it again.
- The gate's keys come from the device registry (`add-device-registry`): each key is listed
  under a device's name, and removing the device removes its keys.

## Capabilities

### New Capabilities

- `ssh-gate`: Members reach the lab's machines by SSH key only, through a gate on the
  bastion that opens no shell and leads nowhere but the lab machines' SSH.

### Modified Capabilities

None.

## Out of scope

The web gate (`add-web-gate`); the host's own sshd (untouched); SSH certificates (OpenSSH CA);
TOTP and FIDO (Q13: later; security keys work as plain keys).

## Impact

The bastion's image (`scripts/builders/alpine/`), `seiaic_techlab/{gate,devices,cli}.py`,
`.env.example`, tests and red-team samples, `docs/lab/gates.md`, a glossary page (gate), AGENTS.md.

Threats it stands against: password guessing, a shell on the bastion, the gate used as a
proxy to the host, the internet or other ports, a lost device's key, a flood of connections,
a gate listening on every network of the host.
