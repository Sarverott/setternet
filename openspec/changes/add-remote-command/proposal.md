# Remote commands on the lab's machines over SSH

## Why

Every procedure of the lab ends with a command on a machine (wg0 up, a firewall read, a container started). Today it is a shell script with `StrictHostKeyChecking=no`: any machine answering on the gateway's address is trusted.

## What Changes

- `seiaic-techlab ssh run <machine> -- <argv...>`: a command on a lab machine through paramiko, key `secrets/lab_ed25519` only.
- Host keys pinned in `secrets/known_hosts`: an unknown key is refused; `seiaic-techlab ssh trust <machine>` records it after showing its fingerprint; a changed key is refused until the old one is forgotten (`ssh forget`), as a new image makes new keys.
- Commands are argument lists, quoted for the remote shell; a timeout and an output cap on every call.
- The client goes through the gateway (a jump) for machines on virbr-lab.

## Capabilities

### New Capabilities

- `remote-command`: Commands on the lab's machines over SSH with pinned host keys.

### Modified Capabilities

None.

## Out of scope

Interactive shells (task lab:ssh stays), file transfer, host keys made at build time (later: the image could carry a key made on the host).

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
