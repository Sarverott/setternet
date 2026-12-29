#!/bin/sh
# A scrapnote named by the current moment, in the current directory (task devlog:scrapnote).
#
#   TITLE="external machine" scrapnote.sh     writes scrapnote-<UNIXUSAT>.md and prints its name
#
# UNIXUSAT is the note's birth in Unix milliseconds. The title comes in through the
# environment, never pasted into this script, so a title with quotes or $(...) stays text.
set -eu
unixusat="$(node -e 'console.log(Date.now())')"
file="scrapnote-$unixusat.md"
printf '# %s\n\n> UNIXUSAT=%s\n\n' "${TITLE:-scrapnote}" "$unixusat" > "$file"
echo "$file"
