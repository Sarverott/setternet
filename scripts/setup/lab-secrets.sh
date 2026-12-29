#!/usr/bin/env bash
# The lab's own keys in secrets/ (gitignored), made only when missing:
#   lab_ed25519 / .pub        SSH into the lab's machines (their authorized key)
#   wg-gateway.key / .pub     WireGuard of lab-gateway
#   wg-peer.key / .pub        WireGuard of the local test peer (task lab:peer)
#   services_host_ed25519     lab-services' own SSH host key, made here so that it is pinned
#                             in known_hosts before the machine ever boots (add-services-vm)
#   bastion_host_ed25519      lab-bastion's, the same way (add-bastion)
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

# a machine's own host key, made here, and its line in known_hosts: the first connection to
# it is checked like any later one (add-services-vm, add-bastion)
#   host_key <name> <address>    secrets/<name>_host_ed25519, pinned for <address>
known="$secrets/known_hosts"
host_key() {
	local name="$1" address="$2" line
	if [ ! -s "$secrets/${name}_host_ed25519" ]; then
		ssh-keygen -q -t ed25519 -N '' -C "lab-$name" -f "$secrets/${name}_host_ed25519"
		echo "made secrets/${name}_host_ed25519" >&2
	fi
	line="$address $(cut -d' ' -f1,2 "$secrets/${name}_host_ed25519.pub")"
	if ! grep -qxF "$line" "$known" 2> /dev/null; then
		# an older key for that address is replaced: the key made here is the machine's
		touch "$known"
		grep -v "^$address " "$known" > "$known.part" || true
		printf '%s\n' "$line" >> "$known.part"
		chmod 0600 "$known.part"
		mv "$known.part" "$known"
		echo "pinned lab-$name ($address) in secrets/known_hosts" >&2
	fi
}
# lab-services at LAB_SERVICES_IP (checked by seiaic-techlab when the seed is made);
# lab-bastion at its address on virbr-ctl, where the host reaches it
host_key services "${LAB_SERVICES_IP:-10.88.0.20}"
host_key bastion 10.77.0.10
