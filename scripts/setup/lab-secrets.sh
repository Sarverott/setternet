#!/usr/bin/env bash
# The lab's own keys in secrets/ (gitignored), made only when missing:
#   lab_ed25519 / .pub        SSH into the lab's machines (their authorized key)
#   wg-gateway.key / .pub     WireGuard of lab-gateway
#   wg-peer.key / .pub        WireGuard of the local test peer (task lab:peer)
# WireGuard keys are made with wireguard-tools in a throwaway Alpine container, as the host
# does not need wireguard-tools for anything else.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
secrets="$root/secrets"
mkdir -p "$secrets"
chmod 0700 "$secrets"

if [ ! -s "$secrets/lab_ed25519" ]; then
	ssh-keygen -q -t ed25519 -N '' -C "setternet-lab" -f "$secrets/lab_ed25519"
	echo "made secrets/lab_ed25519" >&2
fi

for name in wg-gateway wg-peer; do
	[ -s "$secrets/$name.key" ] && continue
	docker run --rm alpine:3 sh -c 'apk add -q wireguard-tools > /dev/null && k=$(wg genkey) && echo "$k" && echo "$k" | wg pubkey' \
		| { read -r key; read -r pub; umask 077; printf '%s\n' "$key" > "$secrets/$name.key"; printf '%s\n' "$pub" > "$secrets/$name.pub"; }
	echo "made secrets/$name.key" >&2
done
