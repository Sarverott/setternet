# A pipe hid a failing check, and the PR was merged

- **Met:** 2026-12-28, PR #37.
- **Topic:** [flow](../solutions/flow.md)

## What happened

`gh pr checks 37 --watch | tail -2 && gh pr merge 37` merged with GitGuardian failing: the exit status of a pipe is that of its last command, `tail`.

## Why

Without `pipefail`, `a | tail && b` runs `b` whatever `a` returned.

## What to do

- Read every check's state: `gh pr checks N --json name,state`, and merge only when each is SUCCESS.
- `set -o pipefail` in scripts that chain on a pipe's result.
