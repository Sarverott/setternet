# QEMU was denied a disk given as a pool volume

- **Met:** 2026-12-28, phase 1 (#10), the first lab:up on Ubuntu 26.04 with libvirt 12.
- **Topic:** [lab](../solutions/lab.md)

## What happened

The domains would not start: QEMU reported "Permission denied" on its own disk image. The kernel log showed no denial at first: the lines were hidden by `kauditd_printk_skb: callbacks suppressed`.

## Why

virt-aa-helper writes the AppArmor profile of each VM from its XML. For a `<disk type='volume'>` (pool and volume names) it writes no rule for the file, and it reads backing chains only below `/var/lib/libvirt/images/`.

## What to do

- Give disks as files: `source = { file = { file = <path> } }`, not as pool volumes.
- Keep the pool under `/var/lib/libvirt/images/` (`pool_path`).
- Look for `apparmor="DENIED"` with `journalctl -k`; a "callbacks suppressed" line means some denials were not printed.
