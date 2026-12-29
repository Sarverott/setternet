# rsyslog dead after the first boot, restarted by cloud-init

- **Met:** 2026-12-29, #86, lab-bastion's first boots.
- **Topic:** [lab](../solutions/lab.md)

## What happened

No machine's logs reached lab-bastion. `rc-service rsyslog status` said `crashed`, nothing
listened on port 514, and `/var/log/messages` ended a few seconds after boot. A restart by
hand worked, and kept working.

## Why

The seed's `runcmd` ended with `rc-service rsyslog restart` (and chronyd's), to start them
again once cloud-init had mounted the log disk and written chrony's upstream. `runcmd` runs
from `cloud-final`, while OpenRC is still starting the default runlevel; the daemon started
from that script did not outlive it.

## What to do

Order instead of restarting: `rc_after="cloud-init"` in `/etc/conf.d/rsyslog` and
`/etc/conf.d/chronyd` (`scripts/builders/alpine/customize.txt`). The `cloud-init` service
mounts the disks and writes files before they start, on every boot. The seed restarts nothing
(`tests/test_bastion.py` checks it).
