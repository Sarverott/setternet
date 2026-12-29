# Getting started

From an empty clone to a lab that proves its own kill-switch, in five commands. Each
step says what it does, so nothing happens to your machine by surprise.

> [!WARNING]
> The lab is an early, unsecured prototype ([lab/security.md](lab/security.md)). Use a
> machine you trust.

## Before you begin

- a Debian or Ubuntu LTS host with hardware virtualization (`/dev/kvm`)
- [Task](https://taskfile.dev), [uv](https://docs.astral.sh/uv/), Node.js with npm, Docker, git
- sudo on that host, once, for step 2

The details, and how to check each: [INSTALLATION.md](INSTALLATION.md).

## 1. The clone

```sh
git clone https://github.com/Sarverott/setternet.git
cd setternet
git switch development
task init MEMBER=<your-name>
```

`task init` makes this clone ready to work in: the Python environment (`uv sync`), the
git hooks that check every commit (`npm ci`), and who you are (`git config bos.member`).
It changes nothing outside the clone.

## 2. The host

```sh
task setup DRY_RUN=1   # only shows what would be done
task setup             # installs OpenTofu and libvirt with QEMU/KVM (asks for sudo)
```

Then log out and in again (or `newgrp libvirt`), so your user's new groups apply, and:

```sh
task setup:check
```

Every line should say what is there; none should say "not installed". More:
[INSTALLATION.md](INSTALLATION.md).

## 3. The lab

```sh
task lab:up
```

A few minutes the first time. It makes the lab's keys in `secrets/` (never committed),
builds the images in Docker (`data/images/`): two OpenWrt images, then Debian's and Alpine's,
baked by libguestfs in a container. Then it asks OpenTofu to create the libvirt networks,
the storage pool and four VMs:

- **lab-gateway**, the router at the end of the tunnel;
- **lab-client**, a stand-in guest for the checks;
- **lab-services**, for the services;
- **lab-bastion**, the entry, which every SSH goes through.

`task lab:plan` shows what it would change, without changing it.

## 4. The upstream

```sh
task lab:peer
```

The gateway sends everything through a WireGuard tunnel to an *upstream*. Until you
point it at a real one, a small container on this host plays that part: the *test peer*,
at 10.200.0.1 inside the tunnel.

## 5. The proof

```sh
task lab:net-check
```

From lab-client, which stands where your dev machine will stand, it tries three
addresses with the tunnel up and again with the tunnel down. Six lines of `ok` mean:
the lab reaches the upstream only through the tunnel, never past it, and with the
tunnel down it reaches nothing at all. Every probe is explained in
[lab/checks.md](lab/checks.md).

## Looking around

```sh
task lab:ssh -- gateway            # a shell on lab-gateway
task lab:ssh -- client             # a shell on lab-client, through lab-bastion
task lab:ssh -- gateway wg show    # one command
```

## Cleaning up

```sh
task lab:peer:down   # the test peer
task lab:down        # the VMs, their disks, the networks, the pool (asks first)
```

Images and keys stay, so the next `task lab:up` is quicker.

## Next

- how the lab is built: [lab/architecture.md](lab/architecture.md)
- pointing it at your real VPN: [lab/gateway.md](lab/gateway.md#a-real-upstream)
- when something does not work: [lab/troubleshooting.md](lab/troubleshooting.md)
