#!/usr/bin/env bash
# An OpenWrt x86-64 image of one role of the lab (gateway, client), made with the official
# Image Builder in Docker: its packages and its first boot baked in, as stock OpenWrt has
# no cloud-init.
#
#   ./build.sh gateway|client      writes data/images/openwrt-<role>.img (raw, gitignored: holds keys)
#
# The first boot's files come from seiaic-techlab, never from text pasted into a script:
# `seiaic-techlab build openwrt <role>` checks every setting and key against a strict form
# (an address, a network, a port, a key) and writes them (src/seiaic-techlab/seiaic_techlab/builders.py):
#   first-boot.sh                 the same for every role, holds no value
#   <role>/config.uci             the role's uci batch, its placeholders filled with checked values
#
# Settings (the shell, .env, then .env.example: the defaults are there):
#   LAB_CONSOLE_MODE     ssh               the serial console: ssh or password (#33)
#   OPENWRT_VERSION      25.12.7
#   LAB_WAN_IP           192.168.150.2     the gateway on virbr-wan
#   LAB_WAN_GATEWAY      192.168.150.1     the host on virbr-wan
#   LAB_WG_ADDRESS       10.200.0.2/24     the gateway in the tunnel
#   LAB_WG_ENDPOINT      192.168.150.1:51820   the upstream; the local test peer by default
#   LAB_WG_ALLOWED_IPS   10.200.0.0/24     what goes through the tunnel (comma-separated)
#   LAB_WG_DNS           (none)            the upstream's DNS; without it DNS goes out by wan
#   LAB_WG_PEER_PUBLIC_KEY  (secrets/wg-peer.pub)   the upstream's key
# Secrets (secrets/, made by scripts/setup/lab-secrets.sh): wg-gateway.key, lab_ed25519.pub;
# console-root.password in password mode (made by seiaic-techlab; only its hash goes in)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
role="${1:?role: gateway or client}"
[ -f "$here/$role/config.uci" ] || { echo "no role $role in $here" >&2; exit 1; }

version="${OPENWRT_VERSION:-25.12.7}"
packages=""
[ "$role" = gateway ] && packages="kmod-wireguard wireguard-tools"

# the build context: files/ of the image, in a private temporary directory (keys inside)
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/files" "$work/out"
uv run --frozen --project "$root" seiaic-techlab --root "$root" build openwrt "$role" --into "$work/files"

echo "OpenWrt $version: the $role image" >&2
# the container's user (buildbot, 1000) writes out/; the mount must be writable by it
chmod 0777 "$work/out"
docker run --rm \
	-v "$work/files:/builder/files:ro" -v "$work/out:/builder/out" \
	"openwrt/imagebuilder:x86-64-v$version" \
	make image PROFILE=generic PACKAGES="$packages" FILES=/builder/files BIN_DIR=/builder/out \
	> "$work/build.log" 2>&1 || { tail -40 "$work/build.log" >&2; exit 1; }

image="$(find "$work/out" -name '*-generic-ext4-combined.img.gz' | head -n 1)"
[ -n "$image" ] || { tail -40 "$work/build.log" >&2; echo "no ext4-combined image was made" >&2; exit 1; }
mkdir -p "$root/data/images"
target="$root/data/images/openwrt-$role.img"
# gzip of OpenWrt images ends with trailing padding, which gunzip reports and ignores
gunzip -c "$image" > "$target.part" 2> /dev/null || [ -s "$target.part" ]
chmod 0600 "$target.part"
mv "$target.part" "$target"
echo "$target" >&2
