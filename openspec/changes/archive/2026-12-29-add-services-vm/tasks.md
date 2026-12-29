# Tasks

## 1. The image

- [x] 1.1 `.env.example`: `LAB_DEBIAN_IMAGE`, `LAB_DEBIAN_IMAGE_SHA512`, `LAB_SERVICES_IP`; their checks in `seiaic_techlab.builders` (https only, 128 hex digits, an address inside the lab, not taken, outside the DHCP range)
- [x] 1.2 libguestfs in a container (`scripts/builders/debian/Dockerfile`) instead of `libguestfs-tools` on the host: no sudo, no change to `/boot` (see design)
- [x] 1.3 `scripts/builders/debian/build.sh`: download, check the SHA-512, refuse on difference, bake with `virt-customize` (`customize.txt`: packages, users `lab` and `svc`, sshd, nftables, resolver), write to `data/images/`
- [x] 1.4 The settings stamp and the builder's files as sources of `task lab:images:services`

## 2. The machine

- [x] 2.1 `task lab:secrets`: `secrets/services_host_ed25519` (0600) and its line in `secrets/known_hosts`
- [x] 2.2 `services/services-vm/main.tf`: base volume, the seed as an ISO volume (made by `build.sh`, so the state never holds the key), the disk, `lab-services` on `virbr-lab`; `services/main.tf` calls it
- [x] 2.3 The gateway's dnsmasq: `services.lab.internal` at `LAB_SERVICES_IP`
- [x] 2.4 `seiaic_techlab.remote`: target `services` as `lab` through the gateway; `task lab:ssh -- services`; `task lab:net-check -- services`

## 3. Verification

- [x] 3.1 Red-team samples: a wrong checksum form, non-https and tricky image URLs, addresses outside the lab, taken or in the DHCP range, YAML smuggled through keys and addresses, malformed host keys (`tests/redteam/test_services_vm_redteam.py`)
- [x] 3.2 On the lab: `podman info` as `svc` reports rootless; `svc` has no sudo; lab-client gets no answer on port 22, the gateway does; the first SSH needs no `trust`; `lab:net-check -- services` passes 6/6; only SSH listens
- [x] 3.3 `task check` passes; `tofu apply` converges (the seed's format: almanac seed-volume-iso-format)
- [x] 3.4 Docs: `docs/lab/services-vm.md`, a glossary page (lab-services), AGENTS.md's commands and layout

Not verified: pulling a container image (the test peer leads nowhere, so no registry is reachable until a real upstream is set).
