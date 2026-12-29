# The services VM: Debian with rootless Podman behind the gateway

## Why

Phase 2 of the roadmap needs a machine for the lab's services (Traefik, LiteLLM, Gitea). It
must sit behind the kill-switch like lab-client, be reachable only with the lab's key, and
run its containers without root. This change makes the machine and nothing on it yet.

## What Changes

- A Debian 13 cloud image, its checksum pinned in `.env.example`, refused when it differs.
- The image baked on the host before first boot (`scripts/builders/debian/`): Podman, nftables,
  the service user, no password logins. The machine needs no network to become what it is.
- `lab-services` in OpenTofu (`services/services-vm/`): 2 vCPU, 4 GB RAM, 20 GB disk, one NIC
  on `virbr-lab` at `10.88.0.20`, cloud-init (NoCloud) for the key, the host key and the address.
- Its SSH host key generated on the host (`secrets/services_host_ed25519`) and pinned before
  the first contact, so this machine is never trusted on first use.
- `seiaic-techlab ssh run services` through the gateway, like lab-client; `task lab:net-check`
  run from the services VM too.

## Capabilities

### New Capabilities

- `services-vm`: A Debian machine behind the gateway, reachable only by the lab's key, running
  rootless Podman, its image and host key checked before use.

### Modified Capabilities

- `remote-command`: a machine whose host key the lab made is known before first contact.

## Out of scope

The containers on it (changes `add-lab-ingress`, `add-ai-gateway`, `add-lab-git`); a second
NIC on `virbr-mgmt` (the services VM needs none); updates after build (rebuild the image);
the Parrot OS dev VM (phase 3).

## Impact

`scripts/builders/debian/`, `services/services-vm/`, `services/main.tf`, `services/Taskfile.yml`,
`scripts/setup/` (libguestfs tools, sudo, run by Sett), `seiaic_techlab/remote.py` (target
`services`), `.env.example`, tests and red-team samples, `docs/lab/services-vm.md`, a glossary page.

Threats it stands against: a poisoned or swapped image, a machine impersonated on first
contact, a way out of the lab that skips the tunnel, a container escape that lands as root.
