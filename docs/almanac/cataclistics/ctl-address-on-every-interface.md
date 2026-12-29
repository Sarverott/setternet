# The consoles of mode bastion answered lab-gateway too

- **Met:** 2026-12-29, #86, the red-team checks of console mode bastion.
- **Topic:** [security](../solutions/security.md)

## What happened

In console mode bastion the serial consoles listen on `10.77.0.1:4501-4502`, the host's
address on virbr-ctl, which only the host and lab-bastion share. From lab-gateway,
`nc 10.77.0.1 4501` got the gateway's own login prompt. From the bastion, the host's sshd and
mail server answered on 10.77.0.1 too.

## Why

Linux answers for any of its addresses on any interface. The gateway's default route is the
host, on virbr-wan, so packets for 10.77.0.1 came in there and were answered. The same rule
lets the bastion reach every service of the host that listens on all addresses. (lab-client
could not: the gateway forwards the lab to the tunnel only.)

## What to do

The host's own nftables table, `scripts/setup/host-firewall.nft`, installed by
`task setup:firewall` (sudo) with a systemd unit:

- 10.77.0.1 is dropped unless it comes in on virbr-ctl;
- from virbr-ctl, only the consoles (from 10.77.0.10), ping and answers are accepted.

Root's password (32+ characters) still guards each console. `task setup:check` says whether the
unit is active. Not yet verified on the host: it needs the owner's sudo.
