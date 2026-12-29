# The lab's front door: Traefik, the lab CA and names under lab.internal

## Why

The services of phase 2 answer at names (`ai.lab.internal`, `git.lab.internal`). One
door should take every request, speak TLS with a certificate the lab trusts, and send
each name to its container. The host needs a way to reach that door, which sits on an
isolated network.

## What Changes

- A lab CA in `secrets/` (`task lab:secrets`), limited by name constraints to `lab.internal`,
  so a stolen CA cannot sign for any other domain. One leaf certificate for the listed names.
- Traefik in rootless Podman on `lab-services`, as a Quadlet unit: ports 80 (redirect only)
  and 443, routes from a file (no container socket), security headers, access log.
- Quadlet units for every service in `services/containers/quadlet/`, checked by a test
  against the same rules `seiaic-techlab containers run` enforces.
- The gateway's dnsmasq names each listed service (`LAB_SERVICES_NAMES`) at the services VM.
- `seiaic-techlab ssh forward services 443`: a forward on `127.0.0.1` of the host through the
  gateway, so the host's browser and tools reach the services before the dev VM exists.

## Capabilities

### New Capabilities

- `lab-ingress`: Requests to `*.lab.internal` services enter through one TLS door with the
  lab's certificate and reach only the services listed.

### Modified Capabilities

- `remote-command`: a forward from the host's loopback to a port of a lab machine.
- `lab-containers`: service definitions (Quadlet units) obey the same refusals as `containers run`.

## Out of scope

ACME and public certificates (no public names); the services behind the door (changes
`add-ai-gateway`, `add-lab-git`); Wiki.js, Excalidraw and Planka (phase 3); access control
beyond each service's own login.

## Impact

`services/containers/quadlet/`, `services/containers/traefik/`, `scripts/lab-secrets.sh` (the CA),
the gateway's `uci-defaults.sh`, `seiaic_techlab/{remote,containers,cli}.py`, `.env.example`,
tests and red-team samples, `docs/lab/ingress.md`, glossary pages (lab CA, Quadlet).

Threats it stands against: a CA that could sign for the internet, a door reachable from
outside the lab, a router that reads the container socket, a forward reachable from the
host's network, names that resolve somewhere unplanned.
