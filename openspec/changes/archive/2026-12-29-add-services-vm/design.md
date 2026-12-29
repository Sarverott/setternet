# Design: the services VM

## Context

Phase 1 left two machines on `virbr-lab` (10.88.0.0/24): lab-gateway (10.88.0.1) and
lab-client (10.88.0.50). Every way out of the network is the gateway's `wg0`; when the
tunnel is down, nothing leaves. The host has no address on `virbr-lab` and reaches the
machines over SSH through the gateway (`ProxyJump`). The services VM joins them the same way.

```mermaid
flowchart LR
    host["host<br/>secrets/, OpenTofu, seiaic-techlab"]
    gw["lab-gateway<br/>10.88.0.1"]
    svc["lab-services<br/>10.88.0.20<br/>rootless Podman"]
    cli["lab-client<br/>10.88.0.50"]
    tun["WireGuard upstream"]
    host ---|"virbr-wan, SSH"| gw
    gw ---|"virbr-lab"| svc
    gw ---|"virbr-lab"| cli
    gw ===|"wg0, the only way out"| tun
```

## Decisions

### The image is baked on the host, not installed at first boot

`scripts/builders/debian/build.sh` takes the checked cloud image and runs `virt-customize`
(libguestfs) on a copy, following `customize.txt`: installs `podman`, `uidmap`,
`slirp4netns`, `passt`, `catatonit`, `nftables`; adds the user `svc` (no password, linger on,
subuids) and the admin `lab` (the lab's key only); turns off password logins and root logins
in sshd; writes the nftables rules. The result goes to `data/images/` like the OpenWrt images.

*Not taken:* installing the packages at first boot through cloud-init. The machine would
need the tunnel (and the corporate network's mirrors) to become what it is, a failed
mirror would leave a half-made machine, and two builds a week apart would differ. Baking
makes the machine the same every time and lets it boot with no network at all. Decided by
Sett (Q9, changelog phase 4).

**Changed while building (#83):** libguestfs runs in a container (`Dockerfile`,
`setternet-guestfs`, its Debian base pinned by digest) instead of `libguestfs-tools` on the
host. Ubuntu keeps `/boot/vmlinuz-*` at 0600, and libguestfs needs a readable kernel for its
appliance: on the host that meant sudo and loosening `/boot` (`dpkg-statoverride`); the
container brings its own kernel and needs only `/dev/kvm` and Docker, like the OpenWrt Image
Builder. The image is still baked on the host, as Q9 decided; `task setup` gains nothing.

### The image is checked against a pinned checksum

`.env.example` names the image's URL and its SHA-512 (`LAB_DEBIAN_IMAGE`,
`LAB_DEBIAN_IMAGE_SHA512`). The builder downloads into `data/images/`, computes the
checksum and refuses on any difference before the image is opened. A new Debian point
release is a commit that changes both lines.

*Not taken:* trusting `SHA512SUMS` fetched next to the image. It comes from the same
server, so whoever can swap the image can swap the list.

### The host key is made on the host

`task lab:secrets` generates `secrets/services_host_ed25519` (0600) and writes its public
half into `secrets/known_hosts` for `10.88.0.20`. cloud-init installs the pair
(`ssh_keys`); the image's own keys were removed by the bake and none are generated. The first `ssh run services`
finds a pinned key, so there is no moment when a stranger's key could be accepted.

*Not taken:* `ssh trust services` on first contact, as for the OpenWrt machines. It works,
but it trusts whatever answers first. OpenWrt's image builder offers no hook for host keys;
cloud-init does, so the services VM need not take that risk.

### A static address, set by cloud-init

`10.88.0.20/24`, gateway and DNS `10.88.0.1`, written by cloud-init's network config. The
gateway's dnsmasq names it `services.lab.internal`.

*Not taken:* a DHCP lease. Traefik's names and the gateway's firewall rules point at the
address; a lease that moved would break both silently.

### Rootless Podman under its own user

Every service runs as `svc` (uid 1001, subuids 100000-165535). `lab` administers the
machine and may `sudo`; `svc` may not. `systemctl --user` with linger starts the services at
boot (Quadlet, change `add-lab-ingress`).

*Not taken:* rootful Podman. A container escape would land as root of the machine; rootless
lands as `svc`, mapped to an unprivileged uid range.

### The machine's own firewall, deny by default

nftables on the VM: input dropped except SSH from `10.88.0.1` (the gateway, the jump host),
and the ports later changes open (80, 443 and 2222 from `10.88.0.0/24`). Output is not
filtered here; the gateway's kill-switch is the outer wall, the VM's rules are the inner.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a swapped or poisoned base image | the download | SHA-512 pinned in the repository, checked before the image is opened |
| a stranger's key accepted on first contact | the first SSH | the host key made on the host and pinned before boot |
| password guessing | sshd | password and root logins off; the lab's key only |
| SSH from another lab machine | `virbr-lab` | nftables on the VM: SSH from the gateway only |
| traffic out around the tunnel | the VM's route | the gateway is the only route; the kill-switch drops all else (checked by `lab:net-check` from the VM) |
| a container escape lands as root | Podman | rootless under `svc`, no sudo for `svc` |
| a hostile setting in `.env` (URL, checksum, address) | settings | the URL must be `https://`; the checksum 128 hex digits; the address inside `10.88.0.0/24` and not the gateway's or client's |
| a secret in the image or the repo | the build | the private host key goes in through the cloud-init seed only (in `data/images/`, gitignored), never into the baked image |

## Risks

- `virt-customize` runs the image's own package manager inside an appliance; a hostile
  image would run code there. The checksum check comes first for that reason.
- The cloud-init seed carries the private host key; it lives in `data/images/` (gitignored)
  and in the libvirt pool. Anyone who can read the pool can impersonate the machine,
  but that person already owns the host.
