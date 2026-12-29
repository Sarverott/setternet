# The vault and log disks were never formatted on Alpine

- **Met:** 2026-12-29, #86, lab-bastion's first boot.
- **Topic:** [lab](../solutions/lab.md)

## What happened

`/srv/vault` and `/var/log/lab` were plain directories of the system disk. cloud-init's log
said `Failed during disk check for /dev/vdc` for `fs_setup`, and `mounts` then found no
`LABEL=vault`.

## Why

cloud-init's disk setup runs `lsblk --pairs`. Alpine's cloud image has only BusyBox's
`lsblk`, which has no options.

## What to do

Install util-linux's `lsblk` package in the image (`scripts/builders/alpine/customize.txt`).
The mounts carry `nofail`, so a disk that is still missing does not stop the boot; check with
`df /srv/vault /var/log/lab` on the bastion.
