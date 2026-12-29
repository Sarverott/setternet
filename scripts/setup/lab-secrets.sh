#!/usr/bin/env bash
# The lab's own keys in secrets/ (gitignored), made only when missing:
#   lab_ed25519 / .pub        SSH into the lab's machines (their authorized key)
#   wg-gateway.key / .pub     WireGuard of lab-gateway
#   wg-peer.key / .pub        WireGuard of the local test peer (task lab:peer)
#   services_host_ed25519     lab-services' own SSH host key, made here so that it is pinned
#                             in known_hosts before the machine ever boots (add-services-vm)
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

# lab-services' host key, and its line in known_hosts: the first connection is checked like
# any later one. The address is LAB_SERVICES_IP (checked by seiaic-techlab when the seed is made).
if [ ! -s "$secrets/services_host_ed25519" ]; then
	ssh-keygen -q -t ed25519 -N '' -C "lab-services" -f "$secrets/services_host_ed25519"
	echo "made secrets/services_host_ed25519" >&2
fi
services_ip="${LAB_SERVICES_IP:-10.88.0.20}"
known="$secrets/known_hosts"
line="$services_ip $(cut -d' ' -f1,2 "$secrets/services_host_ed25519.pub")"
if ! grep -qxF "$line" "$known" 2> /dev/null; then
	# an older key for that address is replaced: the key made here is the machine's
	touch "$known"
	grep -v "^$services_ip " "$known" > "$known.part" || true
	printf '%s\n' "$line" >> "$known.part"
	chmod 0600 "$known.part"
	mv "$known.part" "$known"
	echo "pinned lab-services ($services_ip) in secrets/known_hosts" >&2
fi
