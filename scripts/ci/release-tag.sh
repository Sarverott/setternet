#!/bin/sh
# Which tag release.yml releases: the one given, or the version of .github/bos.json, which
# must be a tag on this commit of `releasing`.
#
#   [INPUT_TAG=v<version>] release-tag.sh     writes tag=<tag> to $GITHUB_OUTPUT
set -eu
if [ -n "${INPUT_TAG:-}" ]; then
	tag="$INPUT_TAG"
else
	tag="v$(jq -r '.versioning.numbers | map(tostring) | join(".")' .github/bos.json)"
	if ! git tag --points-at HEAD | grep -qx "$tag"; then
		echo "::error::$tag does not point at this commit of releasing: bump first (bump.yml or task bump)"
		exit 1
	fi
fi
# a tag is v and three numbers, nothing else (it goes into a command line below)
echo "$tag" | grep -Eqx 'v[0-9]+\.[0-9]+\.[0-9]+' || { echo "::error::not a version tag: $tag"; exit 1; }
echo "tag=$tag" >> "$GITHUB_OUTPUT"
