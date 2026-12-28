# Containers

`seiaic-techlab containers` starts and stops containers through Podman, here or on a lab
machine (`--on services`, through `seiaic-techlab ssh`). A container never owns its host.

```sh
uv run seiaic-techlab containers run web docker.io/library/nginx:alpine \
    -p 127.0.0.1:8088:80 -v site:/usr/share/nginx/html --dry-run    # print the argument list
uv run seiaic-techlab containers ps
uv run seiaic-techlab containers stop web
uv run seiaic-techlab containers rm web
```

## What every container gets

`--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--pids-limit=512`, `--memory 512m`
(`--memory` to change it), and a read-only root filesystem (`--writable` to change it).

## What is checked, and refused

| Part | Allowed | Refused |
| ---- | ------- | ------- |
| name | `[a-z0-9][a-z0-9_.-]{0,62}` | options (`--privileged`), paths, shell characters |
| image | `<registry>/<path>:<tag>` or `@sha256:<digest>`, registry in `LAB_CONTAINER_REGISTRIES` | no registry, no tag, other registries |
| port | `<loopback or private ip>:<host port 1024+>:<container port>` | `0.0.0.0`, public addresses, ports below 1024 |
| volume | `<path below LAB_CONTAINER_DATA>:<absolute container path>[:ro\|rw]`, read-only by default | `..`, absolute host paths, `docker.sock`, links out |
| environment | `NAME=value`, uppercase names, no control characters | anything else |
| options | none beyond the fields above | privileged, host network, PID, IPC, UTS, user namespace, added capabilities, devices, security options, cgroups, sysctls: refused by name |

## Settings

| Setting | Default | What |
| ------- | ------- | ---- |
| `LAB_CONTAINER_ENGINE` | `podman` | or `docker`, which takes the same arguments (to try the commands on a host without Podman) |
| `LAB_CONTAINER_REGISTRIES` | `docker.io/library,ghcr.io,quay.io` | allowed registry prefixes |
| `LAB_CONTAINER_DATA` | `data/containers` | the only place mounts come from (gitignored) |

Tried with Docker on this host: the probe container ran with no capabilities (`CapEff`
zero), a read-only root, no-new-privileges and a PID limit. Not tried yet: Podman itself,
which comes with the services VM (phase 2).
