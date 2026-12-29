#!/bin/sh
# The parts of the standard BOS anatomy this project lacks (task anatomy).
#
#   anatomy.sh <part>...     prints each missing part; fails when one is missing
#
# The list of parts is ANATOMY in the root Taskfile.yml.
missing=0
for part in "$@"; do
	[ -e "$part" ] || { echo "missing: $part"; missing=1; }
done
[ "$missing" = 0 ] && echo "anatomy complete"
exit "$missing"
