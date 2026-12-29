# lab-services

The machine the lab's services will run on (Traefik, LiteLLM, Gitea: the next changes of
phase 2). Debian 13 with rootless Podman, on `virbr-lab` only, behind the gateway's
kill-switch like lab-client. Planned in `openspec/changes/add-services-vm/` (#83).

```sh
task lab:up                                   # builds its image and seed when needed, then the machine
task lab:ssh -- services                      # in, as lab (its host key checked, never trusted on first use)
uv run seiaic-techlab ssh run services -- id  # one command, the same pinned key
task lab:net-check -- services                # the kill-switch, checked from this machine
```

## How it is made

`task lab:images:services` runs `scripts/builders/debian/build.sh`:

1. **The base image, checked.** `LAB_DEBIAN_IMAGE` (a dated Debian 13 `genericcloud` image)
   is downloaded once into `data/images/` over HTTPS only, and its SHA-512 is compared with
   `LAB_DEBIAN_IMAGE_SHA512` before anything opens it. A difference stops the build and
   names both checksums. Both settings are checked by `seiaic-techlab build debian-source`
   (an `https://` URL of a `.qcow2` file, 128 hexadecimal digits). A new Debian point
   release is a commit that changes both lines of `.env.example`.
2. **Baked, without any setting.** A copy is changed by `virt-customize` following
   `customize.txt`: the packages (Podman, `uidmap`, `passt`, `nftables`, ...), the users, sshd's
   and the firewall's configuration (`files/`). libguestfs runs in a container
   (`Dockerfile`, `setternet-guestfs`) with its own kernel, so the host needs neither
   libguestfs nor sudo. The machine needs no network on its first boot to become what it is.
3. **The seed, checked.** What is particular to this machine comes with cloud-init's NoCloud
   seed (`seed/`): its address, the lab's key, and its own host key. `seiaic-techlab build
   debian-seed` checks each value and writes it as a quoted YAML string, so no value can add a
   key or a line. The seed is packed as an ISO (`data/images/services-seed.iso`, 0600: it
   holds the machine's private host key) and given to the machine as a read-only CD.

OpenTofu (`services/services-vm/main.tf`) makes the disk (20 GiB over the image), the seed's
volume and the machine. The state keeps the seed's path only, never its content.

## What it is

| Part | Setting |
| ---- | ------- |
| network | one NIC on `virbr-lab`, `LAB_SERVICES_IP` (10.88.0.20/24), gateway and DNS 10.88.0.1; `services.lab.internal` at the gateway |
| `lab` | the admin: the lab's key only (`secrets/lab_ed25519`), password locked, may `sudo` |
| `svc` | runs the containers, rootless (subuids 100000-165535); no login shell, no sudo, linger on |
| sshd | public keys only, `AllowUsers lab`, no root, two tries |
| firewall | nftables, input dropped but SSH from lab-bastion (10.88.0.10; until #86 the gateway) and ping from the lab; nothing forwarded |
| logs, time | rsyslog sends everything to lab-bastion (queued on disk while it is away); systemd-timesyncd asks lab-bastion only |
| host key | made on the host by `task lab:secrets` (`secrets/services_host_ed25519`) and pinned in `secrets/known_hosts` before the machine boots |
| ports | only SSH listens; LLMNR and mDNS are off |
| resources | 2 vCPU, 4 GB RAM |

## What was checked on the lab

- `podman info` as `svc` reports rootless; `svc`'s `sudo` asks for a password it does not have.
- lab-client gets no answer on the machine's port 22; the gateway got SSH's banner (since #86:
  the bastion does, and the gateway does not).
- The first SSH connection was checked against the pinned key, with no `trust` step.
- `task lab:net-check -- services` passes 6/6: the peer through the tunnel only, and nothing
  at all with `wg0` down.
- No container was pulled yet: the test peer leads nowhere beyond itself, so registries are
  out of reach until a real upstream is set.
