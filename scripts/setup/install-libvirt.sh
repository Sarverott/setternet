#!/usr/bin/env bash
# libvirt with QEMU/KVM: the hypervisor of the lab (ROADMAP, milestone 1). Its daemon
# enabled, and the person of this host in the groups `libvirt` and `kvm`, so
# `virsh -c qemu:///system` and OpenTofu's libvirt provider work without sudo
# (after logging in again).
#
#   ./install-libvirt.sh           install (sudo), what is there already is kept
#   ./install-libvirt.sh --check   only say what is there (exit 1 when something is missing)
#   SETUP_DRY_RUN=1 ./install-libvirt.sh   print the commands, run none
set -euo pipefail
cd "$(dirname "$0")"
. ./common-tools.sh

# Debian / Ubuntu names (checked on Ubuntu 26.04, where qemu-kvm no longer exists):
#   qemu-system-x86 qemu-utils     the machine and qemu-img (qcow2 overlays of cloud images)
#   libvirt-daemon-system          the daemon, its sockets, the groups
#   libvirt-clients virtinst       virsh, virt-install
#   dnsmasq-base                   DHCP and DNS of libvirt's networks
#   genisoimage                    the cloud-init disks of OpenTofu's libvirt provider
#   ovmf                           UEFI for guests that need it
APT_PACKAGES=(qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients virtinst dnsmasq-base genisoimage ovmf)

kvm_ready() { [ -c /dev/kvm ]; }

in_group() { id -nG "$(target_user)" | tr ' ' '\n' | grep -qx "$1"; }

check() {
	local missing=0
	if kvm_ready; then say "KVM: /dev/kvm is there"; else warn "KVM: no /dev/kvm (virtualization off in the firmware, or a VM without nesting)"; missing=1; fi
	if has virsh; then say "libvirt: $(virsh --version) (virsh)"; else warn "libvirt: not installed (task setup)"; missing=1; fi
	if has qemu-system-x86_64; then say "QEMU: $(qemu-system-x86_64 --version | head -n 1)"; else warn "QEMU: not installed"; missing=1; fi
	for group in libvirt kvm; do
		if in_group "$group"; then say "group $group: $(target_user) is in it"; else warn "group $group: $(target_user) is not in it (yet)"; missing=1; fi
	done
	if has virsh && in_group libvirt; then
		if virsh -c qemu:///system version > /dev/null 2>&1; then
			say "qemu:///system answers without sudo"
		else
			warn "qemu:///system does not answer for $(id -un) (log in again after joining the group)"
			missing=1
		fi
	fi
	return "$missing"
}

if [ "${1:-}" = --check ]; then
	check
	exit
fi

kvm_ready || warn "no /dev/kvm here: libvirt installs, but guests will be slow (no hardware virtualization)"

[ "$(pkg_manager)" = apt ] \
	|| die "the package names here are Debian/Ubuntu's; on $(pkg_manager) install libvirt and QEMU/KVM by hand"

say "libvirt: the packages"
pkg_refresh
pkg_install "${APT_PACKAGES[@]}"

say "libvirt: the daemon"
# Debian/Ubuntu still ship the monolithic libvirtd; the modular virtqemud where it does not
if [ "$SETUP_DRY_RUN" = 1 ] || systemctl list-unit-files libvirtd.service > /dev/null 2>&1; then
	as_root systemctl enable --now libvirtd.service
else
	as_root systemctl enable --now virtqemud.socket virtnetworkd.socket
fi

say "libvirt: $(target_user) in the groups libvirt and kvm"
for group in libvirt kvm; do
	in_group "$group" || as_root usermod -aG "$group" "$(target_user)"
done

[ "$SETUP_DRY_RUN" = 1 ] || check || warn "log in again (or: newgrp libvirt) so the new groups apply, then: task setup:check"
