# Design: the SSH gate

## Context

The host has no address on `virbr-lab`; it reaches the lab through the gateway's WAN
address (`LAB_WAN_IP` on `virbr-wan`), and the gateway jumps into `10.88.0.0/24`. The gate
adds one more hop in front, for members who are not at the host.

```mermaid
flowchart LR
    member["member's machine<br/>Chromebook over WireGuard"]
    gate["SSH gate on the host<br/>LAB_GATE_BIND:2200, user labgate"]
    gw["lab-gateway<br/>LAB_WAN_IP:22"]
    m["lab machines<br/>10.88.0.0/24"]
    member ---|"key 1: the gate"| gate
    gate ---|"jump only, permitopen"| gw
    gw ---|"key 2 and 3: the gateway, the machine"| m
```

## Decisions

### A second sshd, not the host's own

The gate is its own OpenSSH process with its own configuration file, host key, port and
unit. The host's sshd (if any) is not touched.

*Not taken:* a `Match User labgate` block in the host's `sshd_config`. It ties the gate to
the host's own SSH policy, a mistake in either file weakens both, and removing the gate
means editing a file the member owns. *Not taken:* an SSH server written in Python
(paramiko has one, the tests use it). It would be the most exposed code in the project
and is not hardened like OpenSSH.

### Jumps only, to the gateway only

`labgate` has `/usr/sbin/nologin` as its shell; the configuration sets `ForceCommand
/usr/sbin/nologin`, `PermitTTY no`, `AllowTcpForwarding local`, `PermitOpen <LAB_WAN_IP>:22`,
`AllowAgentForwarding no`, `AllowStreamLocalForwarding no`, `X11Forwarding no`,
`PermitTunnel no`, `GatewayPorts no`, `PermitUserRC no`, `PermitUserEnvironment no`. Each key
line repeats the limits (`restrict,port-forwarding,permitopen="<LAB_WAN_IP>:22"`), so a
mistake in one place is caught by the other. `ssh -J` uses a direct TCP channel, which these
settings allow to one address and port only.

*Not taken:* a shell for admins on the host. Admins at the host use it directly; from
outside, the lab's machines are where the work is.

### Keys only, few tries, few strangers

`AuthenticationMethods publickey`, `PasswordAuthentication no`,
`KbdInteractiveAuthentication no`, `PermitRootLogin no`, `AllowUsers labgate`,
`MaxAuthTries 2`, `LoginGraceTime 20`, `MaxStartups 4:50:16`, `MaxSessions 4`,
`PerSourcePenalties` on (OpenSSH 9.8 and later), `ClientAliveInterval 60`,
`ClientAliveCountMax 3`. Key types: ed25519 and ed25519-sk, ecdsa-sk; no RSA, no DSA.

### The list of keys is checked

`seiaic-techlab gate ssh add <name> <public key>` accepts one public key of an allowed type,
refuses options in the line (they are written by the tool, never taken from input), refuses
a key already listed, and writes `secrets/gate/authorized_keys` (0600) with the restricted
prefix and a comment `setternet:<name>:<date>`. `remove <name>` takes the line out; the next
connection is refused. `task gates:install` copies the file where sshd reads it
(`/etc/setternet/gate/authorized_keys`, root-owned, 0644) and reloads the unit.

### It binds where it is told, never everywhere

`LAB_GATE_BIND` (shared with the web gate) is one address: the loopback, or an address of
the host's WireGuard interface (Q2). `0.0.0.0`, `::` and addresses of other interfaces are
refused when the configuration is written (BRAINSTORM Q12).

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| password guessing | the gate's sshd | public keys only; 2 tries; penalties per source |
| a shell on the host | session requests | `ForceCommand nologin`, `PermitTTY no`, nologin shell, `restrict` on every key |
| the gate as a proxy to the host's network or the internet | direct TCP channels | `PermitOpen` the gateway's port 22 only, repeated per key |
| a remote forward exposing the member's services on the host | `-R` | `AllowTcpForwarding local`, `GatewayPorts no` |
| agent hijacking on the host | agent forwarding | `AllowAgentForwarding no` |
| a stolen key used forever | keys | `gate ssh remove`; keys dated in their comment; the gateway and the machine check their own keys too |
| a hostile key line (options smuggled in) | `gate ssh add` | the public key parsed, options refused, the prefix written by the tool |
| a flood of connections | the port | `MaxStartups`, `MaxSessions`, `LoginGraceTime`, penalties |
| the gate on every network of the host | bind | `LAB_GATE_BIND` checked: loopback or a WireGuard address only |
| a weak key | key types | ed25519 and security keys only |

## Risks

- The gate runs as a system service (root starts sshd, as OpenSSH requires for privilege
  separation). The configuration is the defence; a test parses it and checks every line above.
- The member's machine holds the key to the gate and to the lab's machines. A security key
  (ed25519-sk) keeps it off the disk; recommended, not required.
