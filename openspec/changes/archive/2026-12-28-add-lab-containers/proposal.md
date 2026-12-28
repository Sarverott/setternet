# Containers of the services VM through Podman

## Why

Phase 2 puts the services (Traefik, LiteLLM, Gitea) in Podman on the services VM. Starting them must not allow a container that owns its host.

## What Changes

- `seiaic-techlab containers ps|run|stop|rm` building `podman` argument lists, run locally or on a lab machine through remote commands.
- Names and images checked before use: names `[a-z0-9][a-z0-9_.-]{0,62}`; images only from allowed registries, with a tag or digest.
- Refused flags: privileged, host network, host PID or IPC, added capabilities, devices, and mounts outside the allowed data directory.

## Capabilities

### New Capabilities

- `lab-containers`: Containers started and stopped through Podman with checked names, images and options.

### Modified Capabilities

None.

## Out of scope

Compose files and Quadlet units (later), building images, registries' credentials.

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
