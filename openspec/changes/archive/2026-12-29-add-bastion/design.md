# Design: the bastion

## Context

Phase 1 reaches the lab machines over SSH through the gateway, and the serial consoles on
the host (a pty, or TCP on `127.0.0.1` in password mode). Q15 puts one machine in front of
everything: the bastion.

```mermaid
flowchart LR
    member["member<br/>host 127.0.0.1, or WireGuard"]
    host["host<br/>libvirt, OpenTofu, lab CA"]
    bastion["lab-bastion, Alpine<br/>gates, SSH router, rsyslog, chrony, vault"]
    gw["lab-gateway<br/>10.88.0.1"]
    svc["lab-services<br/>10.88.0.20"]
    cli["lab-client<br/>10.88.0.50"]
    member ---|"forwarded by the host"| bastion
    host ---|"virbr-ctl 10.77.0.0/24<br/>consoles, libvirt state, screens"| bastion
    bastion ---|"virbr-lab 10.88.0.10"| gw
    bastion ---|"SSH, logs, time"| svc
    bastion ---|"SSH, logs, time"| cli
```

## Decisions

### Alpine, baked on the host

The Alpine `virt` cloud image (nocloud, its SHA-512 pinned in `.env.example`) baked with
`virt-customize` as decided for the services VM (Q9): `openssh`, `rsyslog`, `chrony`,
`nftables`, `python3` with `uv`, `nodejs`, `git`, `github-cli`, `vim`; users `lab` (admin, the
lab's key) and `gate` (the gates' services); no password logins. Alpine because Sett chose it:
small (musl, busybox, OpenRC), few packages to watch.

### A network only the host and the bastion share

`virbr-ctl` (`10.77.0.0/24`, isolated, no DHCP, no gateway) has two members: the host at
`10.77.0.1` and the bastion at `10.77.0.10`. Everything the bastion needs from the host listens
there and nowhere else: the serial consoles (TCP), the read-only lab API (`api serve` on
`10.77.0.1:8750`, the token in the vault), and later the screens (VNC).

*Not taken:* `virbr-mgmt` (`10.99.0.0/24`). It is the dev VM's way to the host (phase 3); a
second member there could reach what is meant for the bastion. *Not taken:* `qemu+ssh://`
from the bastion to the host's libvirt, which would give the bastion control of every
machine and of the host's virtualisation.

### Every SSH passes through it

The bastion's sshd: keys only, as on the services VM. The lab machines accept SSH from
`10.88.0.10` only (nftables on Debian, the firewall on OpenWrt; the gateway keeps its WAN
SSH from the host until the bastion is up, then drops it). `seiaic_techlab.remote` uses the
bastion as its jump: from the host `ssh -J lab@10.77.0.10`, from the bastion directly. The
gateway jump stays as the way to bring the bastion up the first time.

### Consoles in a third mode

`LAB_CONSOLE_MODE=bastion`: each serial console is a TCP server on `10.77.0.1:<port>`, root's
login password set at first boot as in `password` mode (32+ characters, `secrets/`). From
the bastion: `seiaic-techlab console gateway`. The host's `127.0.0.1` has no console ports in
this mode.

### Logs: collected on the lab side, delivered out

Each machine sends its logs to `10.88.0.10:514` over TCP (OpenWrt `logd` with `log_ip` and
`log_proto tcp`, rsyslog on Debian). The bastion's rsyslog accepts only from `10.88.0.0/24`,
writes `/var/log/lab/<machine>/<date>.log` by the sender's address (not by the name it
claims), caps line length (8 KiB) and rate per sender, and rotates daily (14 days).
Delivering out: `task lab:logs` on the host pulls them over SSH into `data/logs-cache/`; if
`LAB_LOG_FORWARD` is set, rsyslog also forwards them over TLS to it.

*Not taken:* UDP. Lost lines are silent, and a sender's address is easier to forge.

### Time: one source for the lab

chrony on the bastion serves `10.88.0.0/24` and takes its own time from `LAB_NTP_UPSTREAM`
(default: the NTP pool) through the tunnel. Machines are pointed at `10.88.0.10`; the
gateway's `sysntpd` too. When the tunnel is down, chrony keeps serving its own clock
(`local stratum 10`) so the lab's machines agree with each other.

### The vault

A second disk (`lab-bastion-vault`) mounted at `/srv/vault` (root, 0700): the device
registry, the gate's passwords (hashed), upstream keys, Gitea's secrets. Services read their
own file only (owner per file). The host keeps the lab CA's key and the bastion's key in
`secrets/`, so the lab can be rebuilt from the host and the bastion can be rebuilt from a
backup of the vault disk.

*Not taken now:* LUKS with a passphrase at boot. It is right for a vault, but someone must
type it at every boot; the pool is root-only on the host, which already owns everything.
Planned as a later step.

### Small surface

The bastion runs sshd, rsyslog, chrony and the gates; nothing listens on `virbr-ctl`. Its
nftables: input from `10.88.0.0/24` to 22 and 514 (TCP), 123 (UDP); from `10.77.0.1` to 22 and
the gates' ports; everything else dropped. Dev tools are installed in the image and never at
run time.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| the bastion taken, all secrets with it | the bastion | few services, nftables, keys only; the lab CA's key stays on the host; the vault readable by root and each secret's owner only |
| SSH to lab machines around the bastion | `virbr-lab` | the machines accept SSH from `10.88.0.10` only |
| consoles reached from elsewhere | the console ports | they listen on `10.77.0.1` only, on a network with two members; root's password required |
| another machine reaches the host's console or API ports | `virbr-ctl` | only the bastion is attached to `virbr-ctl` (a test reads the OpenTofu files) |
| forged log lines in another machine's name | rsyslog | files by sender address, not by the claimed name; TCP only |
| a log flood fills the disk | rsyslog | line cap, rate per sender, rotation, a size cap on `/var/log/lab` |
| shifted time (breaks TLS, TOTP later, logs) | NTP | one upstream through the tunnel; machines trust the bastion only |
| a member's mistake on the bastion (it is also the minimal dev machine) | dev tools | the dev user `lab` is not the gates' user `gate`; the vault is not readable by `lab` without sudo |
| a poisoned base image | the download | SHA-512 pinned, checked before the image is opened |

## Risks

- The bastion is a single point: when it is down, the lab is reached only from the host
  (gateway jump, `virsh console`). That fallback is kept on purpose.
- Alpine's musl can break some Python wheels and Node modules; the gates' code is pure
  Python and plain JavaScript, tested on Alpine in CI by a container.

## Changed while building (#86)

- **No gateway jump to bring the bastion up.** The host reaches the bastion directly on
  `virbr-ctl`, its host key pinned before its first boot, so nothing has to go through the
  gateway first. The gateway keeps its SSH from the host over `virbr-wan` as the way in
  when the bastion is down (the fallback of *Risks*), and takes SSH on the lan from the
  bastion only.
- **SSH into the bastion from the host only.** *Small surface* allowed SSH from
  `10.88.0.0/24` as well; no lab machine needs it, so the bastion takes SSH on `virbr-ctl`
  from `10.77.0.1` only.
- **The host's own rules for `virbr-ctl`** (`task setup:firewall`). Linux answers for its
  addresses on any interface, so lab-gateway reached the consoles on `10.77.0.1` over
  `virbr-wan`, and the bastion reached every host service listening on all addresses. A
  table of the host's own (`scripts/setup/host-firewall.nft`) drops `10.77.0.1` unless it
  comes in on `virbr-ctl`, and lets the bastion reach the consoles only. Installed by the
  owner (sudo); not yet verified on the host.
- **A third disk for the lab's logs** (`/var/log/lab`, 2 GiB). The size cap of
  *Logs* is a filesystem of its own: a flood fills that disk and not the system's.
- **Per-sender rate in nftables** (256 kB/s per address, on port 514), as rsyslog's own rate
  limit is per listener, not per sender. Lines are cut at 8 KiB by rsyslog.
- **The vault's layout.** `/srv/vault` is root's with mode 0711, and each reader has its own
  directory, 0700 (`gate/`). With 0700 on `/srv/vault`, as first written, no reader but root
  could reach its own file.
- **`lab-console` instead of `seiaic-techlab console` on the bastion.** It is a small script
  (socat to `10.77.0.1`). The Python package comes to the bastion with the gates, which run
  there.
- **doas, not sudo**, as Alpine has it: one rule, `permit nopass lab as root`; the image's
  rule for `wheel` and its `alpine` user are removed.
- **One host key.** Alpine's OpenRC makes every missing host key type at each start of sshd;
  `HostKey` names ed25519 only and `sshd_disable_keygen` stops the making.
- **Not built now**, left in `docs/devlog/TODO.md`:
  - forwarding the logs over TLS (`LAB_LOG_FORWARD`), which wants the lab CA;
  - the read-only lab API on `10.77.0.1:8750`;
  - the lab CA's key, which comes with the CA (add-lab-ingress).
