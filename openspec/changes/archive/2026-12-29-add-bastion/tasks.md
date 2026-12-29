# Tasks

## 1. The machine

- [x] 1.1 `.env.example`: `LAB_ALPINE_IMAGE`, `LAB_ALPINE_IMAGE_SHA512`, `LAB_NTP_UPSTREAM`; their checks (`LAB_LOG_FORWARD` left for the TLS forwarding, TODO)
- [x] 1.2 `scripts/builders/alpine/build.sh`: download, check, bake (packages, users `lab` and `gate`, sshd, nftables, rsyslog, chrony)
- [x] 1.3 OpenTofu: `virbr-ctl` (isolated, `10.77.0.0/24`, host `10.77.0.1`), `lab-bastion` on `virbr-lab` and `virbr-ctl`, its system and vault disks, cloud-init with its host key (made on the host, as for the services VM)

## 2. The router and the consoles

- [x] 2.1 `seiaic_techlab.remote`: the bastion as the jump; the bastion reached directly on `virbr-ctl` (no bootstrap through the gateway needed); the gateway over `virbr-wan` as the fallback
- [x] 2.2 Lab machines accept SSH from `10.88.0.10` only (OpenWrt firewall, Debian nftables)
- [x] 2.3 Console mode `bastion`: serial TCP on `10.77.0.1`, root's password at first boot; `lab-console` from the bastion; the host's rules for `virbr-ctl` (`task setup:firewall`)

## 3. Logs and time

- [x] 3.1 rsyslog on the bastion: TCP 514 from the lab, files by sender address, caps, rotation; senders configured on the gateway, the client and the services VM
- [x] 3.2 `task lab:logs`: the logs pulled into `data/logs-cache/<machine>/` (forwarding over TLS left for later, TODO)
- [x] 3.3 chrony on the bastion; every machine and the gateway take time from it

## 4. The vault

- [x] 4.1 The vault disk at `/srv/vault`; a directory per reader, owned by it; the host's `secrets/` keeps the bastion's key (the lab CA's comes with the CA)

## 5. Verification

- [x] 5.1 Red-team samples: an OpenTofu file attaching another machine to `virbr-ctl`; a console listening on `0.0.0.0` or `127.0.0.1` in mode `bastion`; SSH to `lab-services` from lab-client; a log line claiming another machine's name; a 1 MiB log line; a flood of lines; an NTP query from outside the lab; the vault read as `lab` without sudo
- [x] 5.2 On the lab: `ssh run services` jumps through the bastion; a console opens from the bastion; every machine's logs arrive; `chronyc clients` lists every machine; `lab:net-check` passes from the bastion
- [x] 5.3 `task check` passes
- [x] 5.4 Docs: `docs/lab/bastion.md`, a glossary page (bastion), AGENTS.md
