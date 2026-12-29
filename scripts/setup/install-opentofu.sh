#!/usr/bin/env bash
# OpenTofu (`tofu`) from its official APT repository, as https://opentofu.org/docs/intro/install/deb/
# says: two signing keys in /etc/apt/keyrings, the repository in
# /etc/apt/sources.list.d/opentofu.list, the package `tofu`.
# Debian and Ubuntu only (the lab's host, ROADMAP); other systems: the page above.
#
#   ./install-opentofu.sh           install (sudo), nothing when tofu is already there
#   ./install-opentofu.sh --check   only say whether it is there (exit 1 when not)
#   SETUP_DRY_RUN=1 ./install-opentofu.sh   print the commands, run none
set -euo pipefail
cd "$(dirname "$0")"
. ./common-tools.sh

KEYRINGS=/etc/apt/keyrings
SOURCES=/etc/apt/sources.list.d/opentofu.list
REPO=https://packages.opentofu.org/opentofu/tofu/any/

check() {
	if has tofu; then
		say "OpenTofu: $(tofu version | head -n 1)"
		return 0
	fi
	warn "OpenTofu: not installed (task setup)"
	return 1
}

if [ "${1:-}" = --check ]; then
	check
	exit
fi
if check 2> /dev/null; then
	exit 0
fi

[ "$(pkg_manager)" = apt ] \
	|| die "OpenTofu is installed here from its APT repository only; on $(pkg_manager) see https://opentofu.org/docs/intro/install/"

say "OpenTofu: the tools the repository needs"
pkg_refresh
pkg_install apt-transport-https ca-certificates curl gnupg

say "OpenTofu: its signing keys"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
run curl --proto '=https' --tlsv1.2 -fsSL https://get.opentofu.org/opentofu.gpg -o "$work/opentofu.gpg"
run curl --proto '=https' --tlsv1.2 -fsSL https://packages.opentofu.org/opentofu/tofu/gpgkey -o "$work/repo.asc"
run gpg --no-tty --batch --dearmor -o "$work/opentofu-repo.gpg" "$work/repo.asc"
as_root install -d -m 0755 "$KEYRINGS"
put_file 0644 "$work/opentofu.gpg" "$KEYRINGS/opentofu.gpg"
put_file 0644 "$work/opentofu-repo.gpg" "$KEYRINGS/opentofu-repo.gpg"

say "OpenTofu: its repository"
signed="signed-by=$KEYRINGS/opentofu.gpg,$KEYRINGS/opentofu-repo.gpg"
printf 'deb [%s] %s any main\ndeb-src [%s] %s any main\n' "$signed" "$REPO" "$signed" "$REPO" > "$work/opentofu.list"
[ "$SETUP_DRY_RUN" = 1 ] && sed 's/^/     | /' "$work/opentofu.list" >&2
put_file 0644 "$work/opentofu.list" "$SOURCES"

say "OpenTofu: the package"
pkg_refresh
pkg_install tofu

[ "$SETUP_DRY_RUN" = 1 ] || check
