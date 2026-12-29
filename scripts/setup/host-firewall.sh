#!/usr/bin/env bash
# The host's own rules for the lab's control network, virbr-ctl (add-bastion): its address
# 10.77.0.1 answers on virbr-ctl only, and lab-bastion reaches the consoles there and nothing
# else of the host's (./host-firewall.nft says why). A systemd unit loads them at every boot.
#
#   ./host-firewall.sh           install (sudo): /etc/setternet/host-firewall.nft, the unit, started
#   ./host-firewall.sh --check   only say whether the unit is active (no sudo)
#   SETUP_DRY_RUN=1 ./host-firewall.sh   print the commands, run none
set -euo pipefail
cd "$(dirname "$0")"
. ./common-tools.sh

check() {
	if systemctl is-active --quiet setternet-firewall.service; then
		say "host firewall: setternet-firewall is active (virbr-ctl's rules)"
	else
		warn "host firewall: setternet-firewall is not active (task setup:firewall); needed by console mode bastion"
		return 1
	fi
}

if [ "${1:-}" = --check ]; then
	check
	exit
fi

has nft || pkg_install nftables
say "host firewall: the rules and their unit"
as_root install -d -m 0755 /etc/setternet
as_root install -m 0644 host-firewall.nft /etc/setternet/host-firewall.nft
as_root install -m 0644 setternet-firewall.service /etc/systemd/system/setternet-firewall.service
as_root systemctl daemon-reload
as_root systemctl enable setternet-firewall.service
# a restart loads the rules again when they changed (the table is replaced as a whole)
as_root systemctl restart setternet-firewall.service
[ "$SETUP_DRY_RUN" = 1 ] || check
