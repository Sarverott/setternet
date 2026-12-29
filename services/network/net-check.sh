#!/usr/bin/env bash
# The "done when" of phase 1 (#10), checked from a machine behind the gateway:
#   ./net-check.sh [client|services|bastion]    lab-client by default (the stand-in for the dev VM)
#   with the tunnel up   it reaches the peer in the tunnel, and nothing outside it
#   with wg0 down        it reaches nothing at all: the kill-switch
# Needs the lab up (task lab:up) and the upstream: the local test peer (task lab:peer), or a
# real one with LAB_WG_PROBE set to an address behind it. wg0 is brought up again at the end.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
ssh_to() { "$here/lab-ssh.sh" "$@"; }
from="${1:-client}"
case "$from" in client | services | bastion) ;; *) echo "net-check from client, services or bastion, not $from" >&2; exit 2 ;; esac
probe="${LAB_WG_PROBE:-10.200.0.1}"
outside=("${LAB_WAN_GATEWAY:-192.168.150.1}" 1.1.1.1)
failed=0

expect() { # expect reach|block <address> <why>
	# a reach may wait for a WireGuard handshake (a restarted peer has lost its session):
	# up to 5 tries; a block is one try, as more tries could only make it pass wrongly
	local tries=1 _
	[ "$1" = reach ] && tries=5
	got=block
	for _ in $(seq 1 "$tries"); do
		if ssh_to "$from" "ping -c 2 -W 2 $2 > /dev/null 2>&1"; then got=reach; break; fi
	done
	if [ "$got" = "$1" ]; then
		printf '  ok    %-6s %-15s %s\n' "$1" "$2" "$3"
	else
		printf '  FAIL  %-6s %-15s %s (it does %s)\n' "$1" "$2" "$3" "$got"
		failed=1
	fi
}

# right after task lab:up the machines are still booting: up to 90 s for each
wait_for() {
	local _
	for _ in $(seq 1 30); do
		ssh_to "$1" true 2> /dev/null && return 0
		sleep 3
	done
	return 1
}
wait_for gateway || { echo "lab-gateway does not answer: task lab:up" >&2; exit 1; }
wait_for "$from" || { echo "lab-$from does not answer (task lab:up)" >&2; exit 1; }
echo "from lab-$from"

echo "tunnel up"
expect reach "$probe" "through wg0"
for address in "${outside[@]}"; do expect block "$address" "not through wan"; done

echo "wg0 down"
ssh_to gateway "ifdown wg0"
sleep 3
expect block "$probe" "no tunnel, no way"
for address in "${outside[@]}"; do expect block "$address" "still not through wan"; done

ssh_to gateway "ifup wg0"
echo "wg0 up again"
exit "$failed"
