# The pre-commit hook refused commits during a rebase

- **Met:** 2026-12-28, rewriting two unpushed commits' trailers on dev/Sarverott.
- **Topic:** [flow](../solutions/flow.md)

## What happened

`git rebase --exec 'git commit --amend ...'` stopped: the hook said `branch '' breaks the rules`.

## Why

During a rebase HEAD is detached: `git branch --show-current` is empty, and the branch check (rightly) refuses it.

## What to do

- Rewrite unpushed commits by cherry-pick on the branch itself: `git reset --hard <base>`, then `git cherry-pick -n <c>` and `git commit` for each.
- Never `--no-verify` to get past it.
