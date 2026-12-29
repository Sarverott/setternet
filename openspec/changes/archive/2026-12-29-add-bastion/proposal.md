# The bastion: an Alpine machine as the lab's entry

## Why

Sett decided (Q15, changelog phase 4) that the minimal dev machine is an Alpine Linux
machine and the lab's entry: every SSH passes through it, the web gate and the SSH gate run
on it, the serial consoles are reached through it, it collects every machine's logs and
delivers them out, it gives the lab its time, and it keeps the secrets the lab produces.
One small machine with one job, the door of the compound, is easier to watch than a host
that does everything.

## What Changes

- `lab-bastion`: Alpine Linux (virt flavour), 1 vCPU, 512 MB RAM, a system disk and a
  separate vault disk; image baked on the host like the services VM, checksum pinned.
- Two networks: `virbr-lab` at `10.88.0.10` (it reaches every lab machine directly) and a new
  isolated network `virbr-ctl` (`10.77.0.0/24`), where only the host (`10.77.0.1`) and the
  bastion (`10.77.0.10`) live; through it the bastion reaches what only the host has.
- **SSH router:** every SSH to a lab machine jumps through the bastion, `seiaic-techlab ssh`
  included; the lab machines accept SSH from the bastion's address only.
- **Consoles:** a third console mode, `bastion`: the serial consoles listen on `10.77.0.1`
  (never the host's other addresses), with root's login password, reached from the bastion.
- **Logs:** rsyslog on the bastion receives the logs of every lab machine (TCP on
  `10.88.0.10:514`, lab only), keeps them per machine, and delivers them out: the host pulls
  them (`task lab:logs` into `data/logs-cache/`), or rsyslog forwards them over TLS to
  `LAB_LOG_FORWARD` when set.
- **Time:** chrony on the bastion serves the lab (`10.88.0.0/24`); its own source is
  `LAB_NTP_UPSTREAM` through the tunnel. The gateway and every machine take time from it.
- **Secrets:** the vault disk (`/srv/vault`, root only, 0700) keeps the secrets produced
  at run time (device certificates and passwords, upstream keys, Gitea's secrets). The host
  keeps only what makes the lab: the lab CA's key and the key to the bastion.
- **Dev tools:** git, Python with uv, Node, an editor, `gh`; no desktop.

## Capabilities

### New Capabilities

- `bastion`: one Alpine machine through which every way into the lab passes, which collects
  the lab's logs, serves its time and keeps its secrets.

### Modified Capabilities

- `remote-command`: lab machines are reached through the bastion once it exists.
- `console-access`: a console mode `bastion`, consoles reached from the bastion only.

## Out of scope

The gates themselves (changes `add-ssh-gate`, `add-web-gate`, moved onto the bastion); an
encrypted vault disk with a key typed at boot (later; the pool is root-only on the host);
log analysis and alerts; the full dev VM (phase 3).

## Impact

`scripts/builders/alpine/`, `services/bastion/` (OpenTofu), `services/network/main.tf`
(`virbr-ctl`, console listeners, logs and time for the gateway), `seiaic_techlab/{remote,console,cli}.py`,
the services VM's image (logs, time, SSH from the bastion only), `.env.example`, tests and
red-team samples, `docs/lab/bastion.md`, a glossary page, AGENTS.md.

Threats it stands against: one machine that, once taken, holds everything (so its own
surface is kept minimal), consoles reachable from elsewhere, logs that can be forged or
flooded, time that can be shifted, SSH to lab machines around the bastion, secrets on the
host's disk in the clear.
