# Tasks

## 1. The lab CA

- [ ] 1.1 `scripts/lab-secrets.sh`: `secrets/lab-ca.{key,crt}` with name constraints for `lab.internal`; the leaf for the listed names; 0600 for keys
- [ ] 1.2 `.env.example`: `LAB_SERVICES_NAMES=ai,git`; its check in `seiaic_techlab`

## 2. The door

- [ ] 2.1 `services/containers/quadlet/traefik.container` and `services/containers/traefik/{traefik.yml,dynamic.yml}`: file provider only, 80 redirect, 443 with the leaf, headers, limits, access log
- [ ] 2.2 The builder bakes `ip_unprivileged_port_start=80` and opens 80/443 from `10.88.0.0/24` in nftables
- [ ] 2.3 A task that copies the units and the leaf to `lab-services` and starts them (`task lab:services`)
- [ ] 2.4 The gateway's dnsmasq: one `address=` per listed name

## 3. Checks on the host

- [ ] 3.1 `seiaic_techlab.containers`: Quadlet units parsed and checked against the `lab-containers` refusals; a test runs it over `services/containers/quadlet/`
- [ ] 3.2 `seiaic-techlab ssh forward <machine> <port> [--local <port>]` on `127.0.0.1` only

## 4. Verification

- [ ] 4.1 Red-team samples: a unit with `Privileged=true`, `Network=host`, `AddCapability=`, a volume `/`, an image without digest; a forward on `0.0.0.0` or port 22 locally; a name `*`, `..`, `a.b`; a leaf for `example.com` signed by the lab CA rejected by a client
- [ ] 4.2 On the lab: `curl --cacert secrets/lab-ca.crt https://ai.lab.internal` through the forward reaches Traefik; port 80 redirects; an unlisted name does not resolve; nothing listens on the VM but 22, 80, 443
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/lab/ingress.md`, glossary pages (lab CA, Quadlet), AGENTS.md's commands
