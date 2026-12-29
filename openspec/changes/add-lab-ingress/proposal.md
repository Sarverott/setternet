# The lab's front door: Traefik, the lab CA and names under lab.internal

## Why

The services of phase 2 answer at names (`ai.lab.internal`, `git.lab.internal`). One
door should take every request, speak TLS with a certificate the lab trusts, and send
each name to its container. The door serves the inside of the lab only: from outside,
the lab has two gates and nothing else (Q11, changelog phase 4; changes `add-web-gate`,
`add-ssh-gate`).

## What Changes

- A lab CA in `secrets/` (`task lab:secrets`), limited by name constraints to `lab.internal`,
  so a stolen CA cannot sign for any other domain. One leaf certificate for the listed names.
- Traefik in rootless Podman on `lab-services`, as a Quadlet unit: ports 80 (redirect only)
  and 443, routes from a file (no container socket), security headers, access log.
- Quadlet units for every service in `services/containers/quadlet/`, checked by a test
  against the same rules `seiaic-techlab containers run` enforces.
- The gateway's dnsmasq names each listed service (`LAB_SERVICES_NAMES`) at the services VM.

## Capabilities

### New Capabilities

- `lab-ingress`: Requests to `*.lab.internal` services enter through one TLS door with the
  lab's certificate and reach only the services listed.

### Modified Capabilities

- `lab-containers`: service definitions (Quadlet units) obey the same refusals as `containers run`.

## Out of scope

ACME and public certificates (no public names); the services behind the door (changes
`add-ai-gateway`, `add-lab-git`); any way to the door from outside the lab (the gates); Wiki.js, Excalidraw and Planka (phase 3); access control
beyond each service's own login.

## Impact

`services/containers/quadlet/`, `services/containers/traefik/`, `scripts/lab-secrets.sh` (the CA),
the gateway's `uci-defaults.sh`, `seiaic_techlab/containers.py`, `.env.example`,
tests and red-team samples, `docs/lab/ingress.md`, glossary pages (lab CA, Quadlet).

Threats it stands against: a CA that could sign for the internet, a door reachable from
outside the lab, a router that reads the container socket, names that resolve somewhere
unplanned.
