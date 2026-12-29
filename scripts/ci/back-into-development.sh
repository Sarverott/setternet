#!/bin/sh
# After a bump on master: master merged back into development (bump.yml). When the versions
# conflict because development moved meanwhile, a pull request asks a person to settle it.
#
#   TAG=v<version> GH_TOKEN=... back-into-development.sh
set -eu
git fetch origin development
git switch -c back-into-development origin/development
if git merge --no-ff master -m "chore(merge): master $TAG back into development"; then
	git push origin HEAD:development
else
	git merge --abort
	gh pr create --base development --head master \
		--title "chore(merge): master $TAG back into development" \
		--body "development moved while $TAG was made; the versions conflict. Keep $TAG's numbers."
fi
