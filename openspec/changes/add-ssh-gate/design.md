# Design: the SSH gate

## Context

The bastion (`add-bastion`) sits on `virbr-lab` (`10.88.0.10`) and on `virbr-ctl` (`10.77.0.10`),
which only it and the host share. The host forwards its gate port to it.

```mermaid
flowchart LR
    member["member's device<br/>at the host, or over WireGuard"]
    fwd["host<br/>127.0.0.1:2200, gate forward"]
    bastion["lab-bastion sshd<br/>user gate-ssh, jumps only"]
    m["lab machines<br/>10.88.0.0/24 port 22"]
    member ---|"key, checked by the gate"| fwd
    fwd ---|"virbr-ctl"| bastion
    bastion ---|"key, checked again by the machine"| m
```

## Decisions

### The gate is the bastion's sshd, reached through a forward on the host

`seiaic-techlab gate forward` is a small loop of TCP copies (asyncio, standard library): it
listens on `127.0.0.1:<LAB_SSH_GATE_PORT>` (default 2200) and, with `LAB_GATE_WIREGUARD=1`, on
the host's WireGuard address, and connects each client to `10.77.0.10:22`. It reads nothing
and adds nothing; SSH runs end to end between the member and the bastion.

*Not taken:* a second sshd on the host (the previous plan). It needed sudo, a system unit and
an account on the host; Q15 puts every way in on the bastion. *Not taken:* libvirt port
forwarding or nftables DNAT on the host, both needing root and touching the host's firewall.

### Jumps only, to the lab machines' SSH only

`gate-ssh` has `/sbin/nologin`; a `Match User gate-ssh` block sets `ForceCommand /sbin/nologin`,
`PermitTTY no`, `AllowTcpForwarding local`, `PermitOpen 10.88.0.1:22 10.88.0.20:22 10.88.0.50:22`
(regenerated from the lab's machines), `AllowAgentForwarding no`, `AllowStreamLocalForwarding no`,
`X11Forwarding no`, `PermitTunnel no`, `GatewayPorts no`, `PermitUserRC no`. Every key line
repeats the limits (`restrict,port-forwarding,permitopen="..."`).

### Keys only, few tries

`AuthenticationMethods publickey`, no passwords, no keyboard-interactive, no root,
`MaxAuthTries 2`, `LoginGraceTime 20`, `MaxStartups 4:50:16`, `PerSourcePenalties` (OpenSSH 9.8+;
Alpine ships a current OpenSSH). Key types ed25519, ed25519-sk, ecdsa-sk.

Through the forward, every connection comes from the host's `10.77.0.1`, so per-source
penalties would punish everyone at once; the forward therefore limits attempts per client
address itself (5 new connections a minute per address) and logs the real client address
for each connection.

### Keys belong to devices

`seiaic-techlab device key add <device> <public key>` (from the device registry) accepts one
public key of an allowed type, refuses options in the input, and the gate's authorized keys
file is regenerated from the records with the restrictions and a comment `<device>`. Removing
a device removes its keys at the next regeneration, which `device remove` runs.

### Where it listens

`127.0.0.1` by default (Q12); the host's WireGuard address when `LAB_GATE_WIREGUARD=1`;
never `0.0.0.0`, `::` or the LAN address.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| password guessing | sshd | public keys only; 2 tries; the forward's rate limit per client |
| a shell on the bastion | sessions | `ForceCommand nologin`, `PermitTTY no`, `restrict` on every key |
| a proxy to the host, the internet or other ports | direct TCP channels | `PermitOpen` the lab machines' port 22 only, repeated per key |
| a remote forward | `-R` | `AllowTcpForwarding local`, `GatewayPorts no` |
| agent hijacking on the bastion | agent forwarding | off |
| a lost device keeps access | keys | keys listed per device; `device remove` drops them |
| a key line with smuggled options | `device key add` | the key parsed, options refused, the prefix written by the tool |
| the gate on every network of the host | the forward | loopback by default, WireGuard optional, others refused |
| the forward used to reach anything but the gate | the forward | its target is fixed (`10.77.0.10:22`), never taken from input |

## Risks

- The forward is a process on the host; when it stops, the gate is closed, which is the safe
  way to fail. `task gates:up` starts it as a user service.
