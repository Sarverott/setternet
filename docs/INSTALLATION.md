# Installation

What the lab's host needs, what the project installs on it, and how to see that it is
all there.

## The host

| Needs | Why | Check |
| ----- | --- | ----- |
| Debian or Ubuntu LTS, x86-64 | the only systems the setup scripts know (milestone 1 was built on Ubuntu 26.04) | `cat /etc/os-release` |
| hardware virtualization | KVM runs the VMs at native speed | `ls /dev/kvm` |
| about 1 GB of RAM free | lab-gateway takes 256 MB, lab-client 128 MB; later phases need much more (ROADMAP) | `free -h` |
| about 2 GB of disk | the Image Builder in Docker, two images, the VMs' disks | `df -h /var/lib/libvirt` |
| sudo, once | installing packages and joining groups | |

## Tools you install yourself

| Tool | For | Check |
| ---- | --- | ----- |
| [git](https://git-scm.com) | the clone | `git --version` |
| [Task](https://taskfile.dev) | every procedure of the project | `task --version` |
| [uv](https://docs.astral.sh/uv/) | the Python project and commitizen | `uv --version` |
| Node.js and npm | the git hooks (husky) and the BOS core (`npx`) | `node --version` |
| [Docker](https://docs.docker.com/engine/install/) | the OpenWrt Image Builder, the test peer, key generation | `docker run --rm hello-world` |
| [GitHub CLI](https://cli.github.com) | only to work on the project: issues and pull requests | `gh auth status` |

## Tools the project installs: `task setup`

`task setup` runs three scripts of `scripts/setup/`, which use sudo:

- **install-opentofu.sh**: OpenTofu from its official APT repository, as
  [opentofu.org](https://opentofu.org/docs/intro/install/deb/) describes it: two signing
  keys in `/etc/apt/keyrings/`, the repository in `/etc/apt/sources.list.d/opentofu.list`,
  the package `tofu`.
- **install-libvirt.sh**: `qemu-system-x86`, `qemu-utils`, `libvirt-daemon-system`,
  `libvirt-clients`, `virtinst`, `dnsmasq-base`, `genisoimage`, `ovmf`; the libvirt daemon
  enabled; your user in the groups `libvirt` and `kvm`.
- **host-firewall.sh** (`task setup:firewall` on its own): the host's rules for `virbr-ctl`,
  lab-bastion's network, in a table of their own (`/etc/setternet/host-firewall.nft`, loaded
  by `setternet-firewall.service` at boot). The host's address there, 10.77.0.1, answers on
  `virbr-ctl` only, and the bastion reaches the consoles and nothing else of the host's
  ([lab/bastion.md](lab/bastion.md)).

They leave alone what is already there. To see every command before anything runs:

```sh
task setup DRY_RUN=1
```

After it, log out and in again (or `newgrp libvirt`), as new groups apply to new
sessions only.

## Checking

```sh
task setup:check
```

It changes nothing and fails when anything is missing:

```
==> OpenTofu: OpenTofu v1.13.13
==> KVM: /dev/kvm is there
==> libvirt: 12.0.0 (virsh)
==> QEMU: QEMU emulator version 10.2.1
==> group libvirt: <you> is in it
==> group kvm: <you> is in it
==> qemu:///system answers without sudo
```

## The clone

```sh
task init MEMBER=<your-name>
```

`uv sync` (Python, commitizen, pytest), `npm ci` (husky: the hooks that check commit
messages, run `task check` before a commit and the branch's name before a push), and
`git config bos.member <your-name>`.

## Removing it

`task lab:down` removes the lab. The packages stay; remove them with your package
manager (`sudo apt remove tofu libvirt-daemon-system ...`) and the repository file
`/etc/apt/sources.list.d/opentofu.list` with its keys in `/etc/apt/keyrings/opentofu*.gpg`.
