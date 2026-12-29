# lab

The lab on its host: libvirt, OpenTofu, OpenWrt images, the test peer.

- [apparmor-volume-disk](../cataclistics/apparmor-volume-disk.md): QEMU was denied a disk given as a pool volume
- [ubus-etc-0700](../cataclistics/ubus-etc-0700.md): the boot stopped at "procd: - ubus -"
- [diskless-probe-ate-first-boot](../cataclistics/diskless-probe-ate-first-boot.md): a probe without a disk used up the overlay's first boot
- [provider-pool-cannot-update](../cataclistics/provider-pool-cannot-update.md): "Storage pools cannot be updated"
- [pty-path-drift](../cataclistics/pty-path-drift.md): a pty serial console broke the apply: "inconsistent result after apply"
- [image-url-no-rebuild](../cataclistics/image-url-no-rebuild.md): a rebuilt image did not make new machines
- [mode-in-shell-no-rebuild](../cataclistics/mode-in-shell-no-rebuild.md): a setting given only in the shell did not rebuild the images
- [docker-conntrack-stale-peer](../cataclistics/docker-conntrack-stale-peer.md): a new test peer was not found by the old tunnel
- [seed-volume-iso-format](../cataclistics/seed-volume-iso-format.md): the seed's volume broke the apply: "was raw, but now iso"
- [runcmd-restart-kills-daemon](../cataclistics/runcmd-restart-kills-daemon.md): rsyslog dead after the first boot, restarted by cloud-init
- [busybox-lsblk-no-pairs](../cataclistics/busybox-lsblk-no-pairs.md): the vault and log disks were never formatted on Alpine
