# lab-bastion

The lab's entry (Q15). An Alpine machine with one foot in the lab and one in a network that
only the host shares. Every SSH to a lab machine goes through it, every machine sends its logs
to it and takes its time from it, and its vault disk keeps the secrets the lab produces. It is
also the minimal dev machine: Python with uv, Node.js, git, `gh` and vim are in its image.
Planned in `openspec/changes/archive/2026-12-29-add-bastion/`, built in #86; its spec: `openspec/specs/bastion/`.

```sh
task lab:up                                    # builds its image and seed when needed, then the machine
task lab:ssh -- bastion                        # in, as lab (its host key pinned before it booted)
uv run seiaic-techlab ssh run services -- id   # any lab machine, through the bastion
task lab:logs                                  # the lab's logs into data/logs-cache/<machine>/
task lab:net-check -- bastion                  # the kill-switch, checked from the bastion
task setup:firewall                            # once per host (sudo): the host's rules for virbr-ctl
```

## Where it stands

| Interface | Network | Address | What comes in |
| --------- | ------- | ------- | ------------- |
| eth0 | `virbr-lab` | 10.88.0.10/24, route and DNS 10.88.0.1 | logs (TCP 514) and time (UDP 123) from `10.88.0.0/24` |
| eth1 | `virbr-ctl` | 10.77.0.10/24, no route | SSH from the host (10.77.0.1) only |

`virbr-ctl` (`10.77.0.0/24`) is isolated: no forwarding, no DHCP, no DNS. It has two members,
the host and the bastion. `tests/test_bastion.py` fails if any other OpenTofu file attaches a
machine to it. A test from the bastion showed that routing out through the host is refused
(libvirt's rules for isolated networks).

## How it is made

`task lab:images:bastion` runs `scripts/builders/alpine/build.sh`, the way lab-services is made
([services-vm.md](services-vm.md)):

1. **The base image, checked.** `LAB_ALPINE_IMAGE` (Alpine's `cloudinit` qcow2 for nocloud) is
   downloaded over HTTPS and compared with `LAB_ALPINE_IMAGE_SHA512` before anything opens it.
2. **Grown, then baked without any setting.** The copy is grown to 2 GiB (`virt-resize`, the
   cloud image has no free room), then changed by `virt-customize` following `customize.txt`.
   Both run in the shared `setternet-guestfs` container (`scripts/builders/guestfs/`). The
   image's own `alpine` user and its doas rule for `wheel` go.
3. **The seed, checked.** The lab's key, the bastion's own host key and its NTP upstream
   (`LAB_NTP_UPSTREAM`, checked as a host name or address) go in through
   `seiaic-techlab build bastion-seed`. Each value is written as a quoted YAML string.

OpenTofu (`services/bastion/main.tf`) makes three disks:

- the system disk, 8 GiB over the image, made again with every new image or seed;
- the vault, 1 GiB, kept;
- the lab's logs, 2 GiB, kept.

cloud-init formats the vault and log disks only when they hold no filesystem, so a new bastion
mounts the same vault and logs again. `task lab:down` removes them with the rest of the lab.

## What it is

| Part | Setting |
| ---- | ------- |
| `lab` | the admin and the dev user: the lab's key only, password `*` (no password works; OpenSSH refuses keys to a locked account), `doas` to root |
| `gate` | for the gates (add-ssh-gate, add-web-gate): no login, no doas, no SSH |
| sshd | keys only, `AllowUsers lab`, one host key (ed25519); the SSH router: channels to port 22 only (`PermitOpen *:22`), no agent, no X11, no tunnels |
| firewall | nftables: SSH from 10.77.0.1 on eth1; logs and time from the lab on eth0; everything else dropped; nothing forwarded |
| logs | rsyslog on TCP 514, filed by sender address (below) |
| time | chrony serves `10.88.0.0/24`; upstream `LAB_NTP_UPSTREAM` through the tunnel, its own clock at stratum 10 when the tunnel is down |
| vault | `/srv/vault` (its own disk, `nodev,nosuid,noexec`): root's, 0711; a directory per reader, 0700 (`gate/`) |
| consoles | `lab-console gateway\|client`, in console mode bastion |
| resources | 1 vCPU, 1 GB RAM |

## Every SSH through it

The lab's machines take SSH from 10.88.0.10 only:

- lab-services through its nftables;
- the gateway and lab-client through a firewall rule that drops port 22 from the lan unless
  it comes from the bastion.

`seiaic-techlab ssh` and `task lab:ssh` jump through the bastion. The host reaches the
bastion directly on virbr-ctl, so no bootstrap through the gateway is needed. The gateway is
still reached over virbr-wan, from the host only: the way in when the bastion is down
(`task lab:ssh -- gateway`, or `virsh console lab-bastion`).

## Logs

Each machine sends its logs to 10.88.0.10:514 over TCP:

- the gateway and lab-client through OpenWrt's `logd`;
- lab-services through rsyslog, with a queue on disk while the bastion is away.

The bastion files every line by the address its connection came from, never by the name the
line claims: `/var/log/lab/<address>/<YYYY-MM-DD>.log`. Lines are cut at 8 KiB and the rest
dropped. nftables holds each sender to 256 kB/s. The log disk is the limit of the whole, and
files older than 14 days go. `task lab:logs` (`seiaic-techlab logs pull`) brings them to
`data/logs-cache/<machine>/`. It never extracts the archive as it is: only `<address>/<date>.log`
files of virbr-lab are taken, and their paths are made on this side.

## Consoles: mode bastion

With `LAB_CONSOLE_MODE=bastion`, the serial consoles of lab-gateway (4501) and lab-client
(4502) listen on 10.77.0.1. They ask for root's password, as in mode `password`
(`secrets/console-root.password`). From the bastion: `lab-console gateway`. Nothing listens on
127.0.0.1 in this mode.

**Needs `task setup:firewall`.** Linux answers for its addresses on any interface: without the
host's rules, lab-gateway reached these ports over virbr-wan, and the bastion reached the
host's own services listening on all addresses (sshd, mail). The rules (`scripts/setup/host-firewall.nft`)
drop 10.77.0.1 unless it comes in on virbr-ctl, and let the bastion reach the consoles and
nothing else of the host's (almanac case ctl-address-on-every-interface).

## What was checked on the lab

- The first SSH to the bastion was checked against the key pinned before it booted.
  `ssh run services` and `ssh run client` jump through it.
- lab-client gets no answer on port 22 of lab-services or of the gateway. lab-services gets
  none on lab-client's or the gateway's. The bastion gets all three banners.
- `lab` cannot list `/srv/vault` or `/srv/vault/gate`. After the bastion was made again, the
  vault disk still held what the first bastion had made.
- The logs of the gateway, lab-client and lab-services arrive. A line claiming to be
  `lab-gateway`, sent by lab-client, was filed under 10.88.0.50.
- A 1 MiB line was cut to 8 KiB, and the next line still arrived. During a flood from
  lab-services (12,947 lines in 12 s, about the 256 kB/s cap), all 10 of the gateway's lines
  arrived.
- `task lab:logs` wrote the three machines' files.
- `chronyc clients` lists the gateway, lab-client and lab-services. The host's NTP query to
  10.77.0.10 got no answer. Through the test peer there is no public NTP, so the bastion served
  its own clock.
- `task lab:net-check -- bastion` (and from client and services) passes 6/6.
- In mode bastion, `lab-console`'s address answers with the login prompts of both machines, a
  wrong password is refused, and 127.0.0.1:4501 is closed.

Not verified: the host firewall on this host (it needs the owner's sudo; the rules were only
loaded in a throwaway network namespace). Not built yet:

- forwarding the logs over TLS (`LAB_LOG_FORWARD`);
- `seiaic-techlab` itself on the bastion (`lab-console` is a small script for now);
- the lab API on 10.77.0.1.
