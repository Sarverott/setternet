#!/usr/bin/env bash
# An OpenWrt x86-64 image of one role of the lab (gateway, client), made with the official
# Image Builder in Docker: its packages and its first boot (<role>/uci-defaults.sh, filled
# in from the lab's settings and secrets) baked in, as stock OpenWrt has no cloud-init.
#
#   ./build.sh gateway|client   → data/images/openwrt-<role>.img (raw, gitignored: holds keys)
#
# Settings (the shell, .env, then .env.example through Task: the defaults are there):
#   LAB_CONSOLE_MODE     ssh               the serial console: ssh or password (seiaic-techlab, #33)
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
[ -f "$here/$role/uci-defaults.sh" ] || { echo "no role $role in $here" >&2; exit 1; }

version="${OPENWRT_VERSION:-25.12.7}"
secrets="$root/secrets"
need() { [ -s "$secrets/$1" ] || { echo "missing secrets/$1: task lab:secrets" >&2; exit 1; }; cat "$secrets/$1"; }

endpoint="${LAB_WG_ENDPOINT:-192.168.150.1:51820}"
declare -A value=(
	[WAN_IP]="${LAB_WAN_IP:-192.168.150.2}"
	[WAN_GATEWAY]="${LAB_WAN_GATEWAY:-192.168.150.1}"
	[WG_ADDRESS]="${LAB_WG_ADDRESS:-10.200.0.2/24}"
	[WG_ENDPOINT_HOST]="${endpoint%:*}"
	[WG_ENDPOINT_PORT]="${endpoint##*:}"
	[WG_ALLOWED_IPS]="${LAB_WG_ALLOWED_IPS:-10.200.0.0/24}"
	[WG_DNS]="${LAB_WG_DNS:-}"
	[SSH_PUBLIC_KEY]="$(need lab_ed25519.pub)"
	# the console's lines of the first boot, by the mode (LAB_CONSOLE_MODE): seiaic-techlab
	[CONSOLE_FIRST_BOOT]="$(uv run --frozen --project "$root" seiaic-techlab --root "$root" console first-boot)"
)
packages=""
if [ "$role" = gateway ]; then
	value[WG_PRIVATE_KEY]="$(need wg-gateway.key)"
	value[WG_PEER_PUBLIC_KEY]="${LAB_WG_PEER_PUBLIC_KEY:-$(need wg-peer.pub)}"
	packages="kmod-wireguard wireguard-tools"
fi

# the build context: files/ of the image, in a private temporary directory (keys inside)
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/files/etc/uci-defaults" "$work/out"
script="$(cat "$here/$role/uci-defaults.sh")"
for name in "${!value[@]}"; do
	script="${script//@${name}@/${value[$name]}}"
done
if grep -o '@[A-Z_]*@' <<< "$script"; then
	echo "unfilled names above in $role/uci-defaults.sh" >&2
	exit 1
fi
printf '%s\n' "$script" > "$work/files/etc/uci-defaults/99-setternet-$role"
# the Image Builder copies these modes into the image: its /etc must stay 0755 (with 0700
# ubusd cannot read it and the boot stops at "procd: - ubus -"); the script, holding the
# keys, is 0600 there and deleted after the first boot. On this host, the keys stay
# private through $work itself (mktemp -d, 0700).
find "$work/files" -type d -exec chmod 0755 {} +
chmod 0600 "$work/files/etc/uci-defaults/99-setternet-$role"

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
