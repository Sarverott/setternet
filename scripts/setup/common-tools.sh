# known linux package management install like apk and else like that
# shellcheck shell=bash
#
# Sourced by the install scripts of scripts/setup/ (never run on its own): the host's
# package manager, root rights through sudo, and a dry run.
#   SETUP_DRY_RUN=1   print every command that changes the host, run none of them

SETUP_DRY_RUN="${SETUP_DRY_RUN:-0}"

say() { printf '\033[1;34m==>\033[0m %s\n' "$*" >&2; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }
die() { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }
has() { command -v "$1" > /dev/null 2>&1; }

# a command that changes the host: shown, then run (unless a dry run)
run() {
	printf '\033[2m   $ %s\033[0m\n' "$*" >&2
	[ "$SETUP_DRY_RUN" = 1 ] || "$@"
}

# the same, as root: directly when we are root, else through sudo
as_root() {
	if [ "$(id -u)" = 0 ]; then run "$@"; else run sudo "$@"; fi
}

# the person this host is set up for (the one behind sudo, when run as root)
target_user() { printf '%s\n' "${SUDO_USER:-$(id -un)}"; }

# the package manager of this host: apt, dnf, zypper, pacman or apk
pkg_manager() {
	local manager
	for manager in apt-get dnf zypper pacman apk; do
		if has "$manager"; then
			printf '%s\n' "${manager%-get}"
			return
		fi
	done
	die "no known package manager (apt, dnf, zypper, pacman, apk) on this host"
}

pkg_refresh() {
	case "$(pkg_manager)" in
		apt) as_root apt-get update ;;
		dnf) as_root dnf makecache ;;
		zypper) as_root zypper --non-interactive refresh ;;
		pacman) as_root pacman -Sy ;;
		apk) as_root apk update ;;
	esac
}

pkg_install() {
	case "$(pkg_manager)" in
		apt) as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y "$@" ;;
		dnf) as_root dnf install -y "$@" ;;
		zypper) as_root zypper --non-interactive install "$@" ;;
		pacman) as_root pacman -S --needed --noconfirm "$@" ;;
		apk) as_root apk add "$@" ;;
	esac
}

# a file put in place as root with its mode: install -m <mode> <from> <to>
put_file() { as_root install -D -m "$1" "$2" "$3"; }
