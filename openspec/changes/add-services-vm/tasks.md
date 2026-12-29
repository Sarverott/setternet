# Tasks

## 1. The image

- [ ] 1.1 `.env.example`: `LAB_DEBIAN_IMAGE`, `LAB_DEBIAN_IMAGE_SHA512`, `LAB_SERVICES_IP`; their checks in `seiaic_techlab` (https only, 128 hex digits, an address inside the lab and not taken)
- [ ] 1.2 `scripts/setup/`: `libguestfs-tools` (internal task, run by Sett with sudo); `setup:check` reports it
- [ ] 1.3 `scripts/builders/debian/build.sh`: download, check the SHA-512, refuse on difference, bake with `virt-customize` (packages, users `lab` and `svc`, sshd, nftables), write to `data/images/`
- [ ] 1.4 The settings stamp: the image is built again when a setting it depends on changes

## 2. The machine

- [ ] 2.1 `task lab:secrets`: `secrets/services_host_ed25519` (0600) and its line in `secrets/known_hosts`
- [ ] 2.2 `services/services-vm/main.tf`: volume, `libvirt_cloudinit_disk` (key, host key, address), `lab-services` on `virbr-lab`; `services/main.tf` calls it
- [ ] 2.3 The gateway's dnsmasq: `services.lab.internal` at `10.88.0.20`
- [ ] 2.4 `seiaic_techlab.remote`: target `services` through the gateway; `task lab:ssh -- services`

## 3. Verification

- [ ] 3.1 Red-team samples: a wrong checksum, an `http://` image, a checksum of the wrong length, an address outside the lab or taken, a changed host key for `services`
- [ ] 3.2 On the lab: `ssh run services -- podman info` reports rootless; `id svc` has no sudo; SSH from lab-client to the VM is refused; `lab:net-check` from the VM passes with the tunnel up and down
- [ ] 3.3 `task check` passes; `tofu plan -detailed-exitcode` exits 0 after apply
- [ ] 3.4 Docs: `docs/lab/services-vm.md`, a glossary page, AGENTS.md's commands and layout
