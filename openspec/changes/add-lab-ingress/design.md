# Design: the lab's front door

## Context

`lab-services` (change `add-services-vm`) runs rootless Podman under `svc` at
`10.88.0.20`. Clients are the machines on `virbr-lab` and, through an SSH forward, the host.

```mermaid
flowchart LR
    host["host browser<br/>127.0.0.1:8443"]
    gw["lab-gateway<br/>dnsmasq: ai, git"]
    subgraph svc["lab-services 10.88.0.20"]
        traefik["Traefik<br/>:80 redirect, :443 TLS"]
        ai["LiteLLM"]
        git["Gitea"]
    end
    host ---|"SSH forward through the gateway"| traefik
    gw ---|"names to 10.88.0.20"| traefik
    traefik ---|"ai.lab.internal"| ai
    traefik ---|"git.lab.internal"| git
```

## Decisions

### Names are listed, not a wildcard

`LAB_SERVICES_NAMES=ai,git` (default). The gateway's dnsmasq gets one `address=` line per
name, each at `LAB_SERVICES_IP`. Traefik gets one router per name. A name not listed does
not resolve and has no route.

*Not taken:* `address=/lab.internal/10.88.0.20`, a wildcard. Every typo would resolve to the
services VM and get Traefik's 404, hiding the mistake, and machine names under the same
domain would compete with it. A list is the allow-list rule applied to names.

### A lab CA with name constraints

`scripts/lab-secrets.sh` creates `secrets/lab-ca.key` (ECDSA P-256, 0600) and
`secrets/lab-ca.crt` (10 years) with `nameConstraints = critical, permitted;DNS:lab.internal`.
It signs one leaf (`secrets/lab-ingress.{key,crt}`, 397 days) for `<name>.lab.internal` of
every listed name. Only the leaf and its key go to the VM; the CA key never leaves the host.
Clients trust `secrets/lab-ca.crt` only for the lab (`seiaic-techlab ai` passes it as
`verify`; the host's system store is not changed).

*Not taken:* `mkcert`. It installs its CA into the host's system and browser stores, without
name constraints, so a leaked CA key could impersonate any site to this host. *Also not
taken:* self-signed leaves per service, which teach everyone to click through warnings.

### Traefik reads routes from a file, never from the container socket

The file provider (`services/containers/traefik/dynamic.yml`, generated from the list) is the
only provider. Traefik's API and dashboard are off; its metrics are off.

*Not taken:* the Podman/Docker provider with labels. It needs the container socket mounted
into Traefik, and whoever owns that socket owns every container, so a bug in the router
would become control of the machine.

### Quadlet units, checked like `containers run`

Every service is a `.container` unit in `services/containers/quadlet/`, copied to
`~svc/.config/containers/systemd/` and started by systemd (`--user`, linger). A test parses
each unit and applies the rules of `lab-containers`: `DropCapability=all`,
`NoNewPrivileges=true`, `ReadOnly=true` unless a reason is written beside it, images from
`LAB_CONTAINER_REGISTRIES` pinned by digest, volumes only below `/srv/lab/`, no
`Network=host`, no `PodmanArgs` that add privileges or devices. A hostile unit fails the test.

*Not taken:* podman-compose. It is one more tool to install and keep, it does not restart
services at boot without extra glue, and its files allow anything Compose allows.

### Ports below 1024 for the rootless user

`net.ipv4.ip_unprivileged_port_start=80` on the VM (baked by the builder), so Traefik binds
80 and 443 as `svc`. Traefik publishes on `10.88.0.20` only, not on `0.0.0.0`.

*Not taken:* rootful Podman for Traefik alone; a redirect from 443 to 8443 by nftables (two
places to read when a port is wrong).

### The host reaches the door through SSH

`seiaic-techlab ssh forward services 443 [--local 8443]` opens a paramiko forward through the
gateway and listens on `127.0.0.1` only. The local port must be 1024 or above; any address
but the loopback is refused. The member adds `127.0.0.1 ai.lab.internal git.lab.internal`
to `/etc/hosts` or calls with `--resolve` (documented, not done for them).

*Not taken:* a host address on `virbr-lab`. The host has none by design (phase 1): the lab
reaches the host only through the gateway.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| the CA used to impersonate other sites | a stolen `lab-ca.key` | name constraints: the CA signs for `lab.internal` only; the key stays in `secrets/` on the host |
| the host's browser trusts the CA for everything | trust stores | the CA is never installed in system stores; tools pass it explicitly |
| the router controls the containers | the container socket | file provider only, no socket mounted |
| a service unit that owns the machine | `quadlet/*.container` | the unit test applies the `lab-containers` refusals |
| a forward that the host's network can use | `ssh forward` | the listener binds `127.0.0.1` only; other addresses refused |
| the door reached from outside the lab | Traefik's ports | published on `10.88.0.20`; the VM's nftables allow 80/443 from `10.88.0.0/24` only; the host has no route |
| names resolving to unplanned places | `LAB_SERVICES_NAMES` | each name checked (`[a-z0-9-]{1,30}`), listed one by one, no wildcard |
| request smuggling or floods into the services | HTTP | Traefik's limits: request body cap per router, read and header timeouts |
| plain HTTP carrying tokens | port 80 | port 80 only redirects; HSTS on 443 |

## Risks

- Traefik itself is now the most exposed program in the lab. Its image is pinned by digest;
  a bump is a reviewed commit.
- Name constraints are honoured by current TLS libraries (OpenSSL, Go, NSS, rustls); an old
  client that ignores them would trust the CA wider. Clients in the lab are current.
