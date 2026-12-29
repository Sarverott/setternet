#!/usr/bin/env bash
# SSH into a machine of the lab with its own key (secrets/lab_ed25519):
#   ./lab-ssh.sh gateway [command]   lab-gateway, on virbr-wan (only the host may)
#   ./lab-ssh.sh client  [command]   lab-client, on virbr-lab, through the gateway
#   ./lab-ssh.sh services [command]  lab-services as lab, through the gateway, its host key
#                                    checked against secrets/known_hosts (pinned before it booted)
# The OpenWrt machines' host keys are not kept: they are made again with every new image.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
key="$root/secrets/lab_ed25519"
[ -s "$key" ] || { echo "missing secrets/lab_ed25519: task lab:secrets" >&2; exit 1; }
gateway="${LAB_WAN_IP:-192.168.150.2}"
opts=(-i "$key" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5)
who="${1:?gateway or client}"
shift
case "$who" in
	gateway) exec ssh "${opts[@]}" "root@$gateway" "$@" ;;
	client) exec ssh "${opts[@]}" -o ProxyCommand="ssh ${opts[*]} -W %h:%p root@$gateway" root@10.88.0.50 "$@" ;;
	services)
		pinned=(-i "$key" -o StrictHostKeyChecking=yes -o "UserKnownHostsFile=$root/secrets/known_hosts" -o LogLevel=ERROR -o ConnectTimeout=5)
		exec ssh "${pinned[@]}" -o ProxyCommand="ssh ${opts[*]} -W %h:%p root@$gateway" "lab@${LAB_SERVICES_IP:-10.88.0.20}" "$@" ;;
	*) echo "no machine $who (gateway, client, services)" >&2; exit 1 ;;
esac
