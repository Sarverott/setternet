#!/usr/bin/env bash
# lab-bastion's image and its cloud-init seed (add-bastion):
#
#   ./build.sh     writes data/images/alpine-bastion.qcow2 and data/images/bastion-seed.iso
#
# 1. Alpine's cloud image named by LAB_ALPINE_IMAGE is downloaded once into data/images/ and
#    its SHA-512 compared with LAB_ALPINE_IMAGE_SHA512 before anything opens it; a difference
#    stops the build (seiaic-techlab build alpine-source checks both settings);
# 2. a copy is baked with customize.txt by virt-customize in the setternet-guestfs container
#    (../guestfs/Dockerfile): packages (fetched by the build from Alpine's mirrors, on this
#    host), users, sshd, nftables, rsyslog, chrony; no setting goes into the image;
# 3. the seed (seed/: the lab's key, the bastion's own host key, the NTP upstream) is filled
#    by seiaic-techlab build bastion-seed, every value checked, and packed as a NoCloud ISO.
# Both outputs are 0600 and gitignored: the seed holds the machine's private host key.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
images="$root/data/images"
techlab=(uv run --frozen --project "$root" seiaic-techlab --root "$root")
mkdir -p "$images"

# 1. the base image, checked
read -r url sha512 < <("${techlab[@]}" build alpine-source)
base="$images/$(basename "$url")"
if [ ! -s "$base" ]; then
	echo "downloading $url" >&2
	curl --proto '=https' --tlsv1.2 -sSfL -o "$base.part" "$url"
	mv "$base.part" "$base"
fi
got="$(sha512sum "$base" | cut -d' ' -f1)"
if [ "$got" != "$sha512" ]; then
	echo "the base image's SHA-512 differs from LAB_ALPINE_IMAGE_SHA512:" >&2
	echo "  expected $sha512" >&2
	echo "  got      $got" >&2
	echo "nothing was built; $base is left for a look (delete it to download again)" >&2
	exit 1
fi
echo "base image checked: $(basename "$base")" >&2

# the build context, private (mktemp -d is 0700)
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# 2. baked in the guestfs container, on a copy grown to 2 GiB first (the cloud image has room
#    for itself only, and the dev tools take some 300 MiB); the root filesystem (sda3) takes
#    the new room. The machine's disk grows again at its first boot (cloud-init's growpart).
cp "$base" "$work/base.qcow2"
docker build -q -t setternet-guestfs "$here/../guestfs" > /dev/null
echo "baking with virt-customize (a few minutes)" >&2
docker run --rm --device /dev/kvm \
	-v "$work:/work" -v "$here:/builder:ro" -w /builder \
	setternet-guestfs sh -c 'qemu-img create -q -f qcow2 /work/disk.qcow2 2G &&
		virt-resize -q --expand /dev/sda3 /work/base.qcow2 /work/disk.qcow2 &&
		virt-customize -a /work/disk.qcow2 --commands-from-file /builder/customize.txt' \
	> "$work/bake.log" 2>&1 || { tail -40 "$work/bake.log" >&2; exit 1; }

install -m 0600 "$work/disk.qcow2" "$images/alpine-bastion.qcow2.part"
mv "$images/alpine-bastion.qcow2.part" "$images/alpine-bastion.qcow2"

# 3. the seed, every value checked, as a NoCloud ISO (volume id cidata)
mkdir -p "$work/seed"
"${techlab[@]}" build bastion-seed --into "$work/seed"
xorriso -as mkisofs -quiet -output "$work/seed.iso" -volid cidata -joliet -rock \
	"$work/seed/user-data" "$work/seed/meta-data" "$work/seed/network-config"
install -m 0600 "$work/seed.iso" "$images/bastion-seed.iso"
echo "$images/alpine-bastion.qcow2" >&2
echo "$images/bastion-seed.iso" >&2
