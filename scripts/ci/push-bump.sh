#!/bin/sh
# The bump, its tag, and `releasing` pushed (bump.yml).
#
#   BRANCH=<branch> TAG=v<version> push-bump.sh
set -eu
git push origin "HEAD:$BRANCH" "$TAG"
git push origin "HEAD:releasing" \
	|| echo "::warning::releasing has commits the bump does not; the release is made from $TAG anyway"
