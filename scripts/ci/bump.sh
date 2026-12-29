#!/bin/sh
# The bump of bump.yml: commitizen moves the version, the versions are checked, the tag is
# given to the next steps.
#
#   INCREMENT=PATCH|MINOR|MAJOR bump.sh     writes tag=v<version> to $GITHUB_OUTPUT
set -eu
case "${INCREMENT:-}" in
PATCH | MINOR | MAJOR) ;;
*) echo "::error::INCREMENT is not PATCH, MINOR or MAJOR: ${INCREMENT:-none}"; exit 1 ;;
esac
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
uv run --frozen cz bump --yes --increment "$INCREMENT"
uv run --frozen python scripts/devtools/flow.py check-versions
echo "tag=v$(uv run --frozen cz version --project)" >> "$GITHUB_OUTPUT"
