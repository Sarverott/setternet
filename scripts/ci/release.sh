#!/bin/sh
# The GitHub release of a tag (release.yml): its notes are the tag's section of CHANGELOG.md,
# with .github/RELEASE_NOTICE.md above them while it exists (the early-state warning, #29).
# Patch versions are pre-releases; minor and major ones are releases.
#
#   TAG=v<version> GH_TOKEN=... release.sh
set -eu
if gh release view "$TAG" > /dev/null 2>&1; then
	echo "$TAG is released already"
	exit 0
fi
# the section of CHANGELOG.md under "## <tag> (<date>)"
awk -v tag="$TAG" '
	$0 ~ "^## " tag "( |$)" { found = 1; next }
	found && /^## / { exit }
	found { print }
' CHANGELOG.md > notes.md
[ -s notes.md ] || echo "Version $TAG." > notes.md
if [ -s .github/RELEASE_NOTICE.md ]; then
	sed "s|@TAG@|$TAG|g" .github/RELEASE_NOTICE.md | cat - notes.md > notes.with-notice.md
	mv notes.with-notice.md notes.md
fi
prerelease=""
case "$TAG" in *.0) ;; *) prerelease="--prerelease" ;; esac
# shellcheck disable=SC2086 # $prerelease is one flag or nothing
gh release create "$TAG" --verify-tag --title "$TAG" --notes-file notes.md $prerelease
