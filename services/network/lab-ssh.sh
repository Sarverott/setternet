#!/usr/bin/env bash
# SSH into a machine of the lab with its own key (secrets/lab_ed25519):
#   ./lab-ssh.sh bastion [command]   lab-bastion as lab, on virbr-ctl (only the host is there)
#   ./lab-ssh.sh gateway [command]   lab-gateway, on virbr-wan (only the host may): the way in
#                                    when the bastion is down
#   ./lab-ssh.sh client  [command]   lab-client, on virbr-lab, through the bastion
#   ./lab-ssh.sh services [command]  lab-services as lab, through the bastion
# The host keys of lab-bastion and lab-services are checked against secrets/known_hosts
# (pinned before they booted); the OpenWrt machines' are not kept: they are made again with
# every new image (seiaic-techlab ssh trust pins them for the control plane).
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
key="$root/secrets/lab_ed25519"
[ -s "$key" ] || { echo "missing secrets/lab_ed25519: task lab:secrets" >&2; exit 1; }
gateway="${LAB_WAN_IP:-192.168.150.2}"
bastion=10.77.0.10
common=(-i "$key" -o IdentitiesOnly=yes -o LogLevel=ERROR -o ConnectTimeout=5)
opts=("${common[@]}" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null)
pinned=("${common[@]}" -o StrictHostKeyChecking=yes -o "UserKnownHostsFile=$root/secrets/known_hosts")
jump="ssh ${pinned[*]} -W %h:%p lab@$bastion"
who="${1:?bastion, gateway, client or services}"
shift
case "$who" in
	bastion) exec ssh "${pinned[@]}" "lab@$bastion" "$@" ;;
	gateway) exec ssh "${opts[@]}" "root@$gateway" "$@" ;;
	client) exec ssh "${opts[@]}" -o ProxyCommand="$jump" root@10.88.0.50 "$@" ;;
	services) exec ssh "${pinned[@]}" -o ProxyCommand="$jump" "lab@${LAB_SERVICES_IP:-10.88.0.20}" "$@" ;;
	*) echo "no machine $who (bastion, gateway, client, services)" >&2; exit 1 ;;
esac
