# The SSH gate: the developers' and admins' way into the lab

## Why

Sett decided (Q11, changelog phase 4) that the lab is one compound with two gates and no
other open ports: the web gate, and an SSH gate for developers and admins. The SSH gate
lets a member at another machine (the Chromebook over WireGuard, Q2) reach the lab's
machines with keys, and nothing else: no shell on the host, no way to the host's own
network, no proxy to the internet.

## What Changes

- A separate OpenSSH server for the gate on the host (`setternet-ssh-gate.service`), with its
  own configuration (`services/gates/ssh/sshd_config`), its own host key in `secrets/gate/`,
  on `LAB_SSH_GATE_PORT` (default 2200) at `LAB_GATE_BIND` only.
- One account, `labgate`, without a shell; keys listed in `secrets/gate/authorized_keys`, each
  line restricted to jumps: `restrict,port-forwarding,permitopen="<gateway>:22"`.
- The way in is a jump: `ssh -J labgate@<host>:2200,root@<gateway> lab@10.88.0.20`. The gate
  checks the member's key, the gateway checks it again, the machine a third time.
- `seiaic-techlab gate ssh add|remove|list <name> <public key>`: the list of keys, checked.
- `task gates:install` (sudo, run by Sett): the account, the unit, the configuration.

## Capabilities

### New Capabilities

- `ssh-gate`: Members reach the lab's machines from outside the host by SSH key only,
  through a gate that opens no shell and leads nowhere but the lab.

### Modified Capabilities

None.

## Out of scope

The web gate (change `add-web-gate`); the host's own sshd (left as it is); firewall rules on
the host (the gate binds where it is told; a host firewall is the member's); certificates for
SSH (OpenSSH CA); hardware keys (they work as any key, not required).

## Impact

`services/gates/ssh/`, `scripts/setup/` (the install, sudo), `scripts/lab-secrets.sh` (the
gate's host key), `seiaic_techlab/{gate,cli}.py`, `.env.example`, tests and red-team samples,
`docs/lab/gates.md`, a glossary page (gate), AGENTS.md.

Threats it stands against: password guessing, a shell on the host, the gate used as a proxy
to the host's network or the internet, a stolen key used forever, a flood of connections,
a gate listening on every network of the host.
