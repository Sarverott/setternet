#!/bin/sh
# A lab machine's first boot (OpenWrt): run once from /etc/uci-defaults/ and then deleted.
#
# It holds no value of its own. What the machine is - addresses, keys, firewall - was
# checked and written into /etc/setternet/ by seiaic-techlab when the image was built
# (src/seiaic-techlab/seiaic_techlab/builders.py, from <role>/config.uci); this script only
# applies it and then removes the files that hold secrets.
#
#   /etc/setternet/config.uci   the role's settings, a uci batch (the gateway's WireGuard key inside)
#   /etc/setternet/root.hash    root's password hash, in console mode password only
#
# The lab's SSH key is baked directly as /etc/dropbear/authorized_keys.

dir=/etc/setternet

# a failed batch exits non-zero: OpenWrt keeps this script and tries again on the next boot
uci -q batch < "$dir/config.uci" || exit 1
uci commit

if [ -s "$dir/root.hash" ]; then
	hash="$(cat "$dir/root.hash")"
	# checked when it was written; checked again here, as it goes into sed
	case "$hash" in
	'$6$'*) ;;
	*) echo "setternet: root.hash is not a SHA-512 crypt hash" >&2; exit 1 ;;
	esac
	case "$hash" in
	*[!./0-9A-Za-z\$]*) echo "setternet: root.hash holds other characters" >&2; exit 1 ;;
	esac
	sed -i "s|^root:[^:]*:|root:$hash:|" /etc/shadow
fi

rm -f "$dir/config.uci" "$dir/root.hash"
exit 0
