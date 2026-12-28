# Troubleshooting

Problems already met while building the lab, how they looked, and what fixed them. Each
has its full case, with why it happened, in the [almanac](../almanac/README.md).

## A VM does not start: "Could not open '...img': Permission denied"

**Seen:** `task lab:up` fails with "Domain was defined but failed to start", QEMU cannot
open a disk under `/var/lib/libvirt/images/setternet/`, and no AppArmor denial appears in
the log (the kernel rate-limits them: "kauditd_printk_skb: N callbacks suppressed").

**Cause:** on Ubuntu 26.04 with libvirt 12, AppArmor's helper (`virt-aa-helper`) writes
no rule for a disk given as a pool volume (`<disk type='volume'>`), and it may read
backing images only under `/var/lib/libvirt/images/`.

**Fix (in place):** disks are given as files (`source = { file = ... }`), and the pool is
under `/var/lib/libvirt/images/setternet`.

## The boot stops at "procd: - ubus -", and the console gives no shell

**Cause:** the image's `/etc` was mode 0700: the Image Builder copies the modes of the
files it is given, and `ubusd` (not root) could not read it.

**Fix (in place):** `build.sh` makes every directory of the files 0755; the keys stay
private on the host through the temporary directory itself.

**How to tell:** boot the stock image of the same version and compare; read a mode inside
an image without mounting it: `debugfs -R 'stat /etc' <the root partition>`.

## The first boot did not apply (wrong addresses, no wg0)

**Cause:** the first boot runs once. If a machine's disk was ever booted another way (for
example by a test domain without network cards), its first boot is already spent.

**Fix:** make the machine again from its image: `task lab:down`, `task lab:up`. A new
image does this by itself.

## `task lab:net-check`: "FAIL reach 10.200.0.1" right after `task lab:peer`

**Cause:** the test peer was made again, but the gateway's UDP flow still goes through
Docker's old NAT entry (conntrack), to the removed container; the keepalives keep that
entry alive.

**Fix (in place):** `task lab:peer` starts the gateway's wg0 again (a new port, a new
flow). By hand: `task lab:ssh -- gateway ifup wg0`.

## OpenTofu: "Storage pools cannot be updated"

**Cause:** the libvirt provider (0.9.9) tries to change a pool in place when its path
changes.

**Fix:** `task lab:down`, then `task lab:up`.

## Seeing inside

| Look at | How |
| ------- | --- |
| a machine's console, its boot | `task lab:console -- gateway` (or `client`): by `LAB_CONSOLE_MODE`, `virsh console` (ssh) or 127.0.0.1:4501/4502 with root's password from `secrets/console-root.password` (password); leave with Ctrl-] |
| the tunnel | `task lab:ssh -- gateway wg show` |
| the firewall | `task lab:ssh -- gateway uci show firewall` |
| the machines | `virsh -c qemu:///system list --all` |
| the networks | `virsh -c qemu:///system net-list --all` |
| what OpenTofu would do | `task lab:plan` |
