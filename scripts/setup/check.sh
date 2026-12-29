#!/bin/sh
# What the lab needs on this host, and whether it is there (task setup:check). Changes nothing.
# Both checks are always shown; it fails when either misses something.
here="$(cd "$(dirname "$0")" && pwd)"
status=0
"$here/install-opentofu.sh" --check || status=1
"$here/install-libvirt.sh" --check || status=1
exit "$status"
