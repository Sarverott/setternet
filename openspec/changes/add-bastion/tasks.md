# Tasks

## 1. The machine

- [ ] 1.1 `.env.example`: `LAB_ALPINE_IMAGE`, `LAB_ALPINE_IMAGE_SHA512`, `LAB_NTP_UPSTREAM`, `LAB_LOG_FORWARD` (empty); their checks
- [ ] 1.2 `scripts/builders/alpine/build.sh`: download, check, bake (packages, users `lab` and `gate`, sshd, nftables, rsyslog, chrony)
- [ ] 1.3 OpenTofu: `virbr-ctl` (isolated, `10.77.0.0/24`, host `10.77.0.1`), `lab-bastion` on `virbr-lab` and `virbr-ctl`, its system and vault disks, cloud-init with its host key (made on the host, as for the services VM)

## 2. The router and the consoles

- [ ] 2.1 `seiaic_techlab.remote`: the bastion as the jump once it exists; the gateway jump as the bootstrap
- [ ] 2.2 Lab machines accept SSH from `10.88.0.10` only (OpenWrt firewall, Debian nftables)
- [ ] 2.3 Console mode `bastion`: serial TCP on `10.77.0.1`, root's password at first boot; `seiaic-techlab console` from the bastion

## 3. Logs and time

- [ ] 3.1 rsyslog on the bastion: TCP 514 from the lab, files by sender address, caps, rotation; senders configured on the gateway, the client and the services VM
- [ ] 3.2 `task lab:logs`: the logs pulled into `data/logs-cache/`; forwarding over TLS when `LAB_LOG_FORWARD` is set
- [ ] 3.3 chrony on the bastion; every machine and the gateway take time from it

## 4. The vault

- [ ] 4.1 The vault disk at `/srv/vault`; a file per secret, owned by its reader; the host's `secrets/` keeps the lab CA's key and the bastion's key

## 5. Verification

- [ ] 5.1 Red-team samples: an OpenTofu file attaching another machine to `virbr-ctl`; a console listening on `0.0.0.0` or `127.0.0.1` in mode `bastion`; SSH to `lab-services` from lab-client; a log line claiming another machine's name; a 1 MiB log line; a flood of lines; an NTP query from outside the lab; the vault read as `lab` without sudo
- [ ] 5.2 On the lab: `ssh run services` jumps through the bastion; a console opens from the bastion; every machine's logs arrive; `chronyc clients` lists every machine; `lab:net-check` passes from the bastion
- [ ] 5.3 `task check` passes
- [ ] 5.4 Docs: `docs/lab/bastion.md`, a glossary page (bastion), AGENTS.md
