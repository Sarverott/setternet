# A failed commit left its files staged, and the next commit took them

- **Met:** 2026-12-28, #57, committing the AI bridge.
- **Topic:** [flow](../solutions/flow.md)

## What happened

The pre-commit hook refused the `feat(ai)` commit (a failing test). Its files stayed in the
index. The next command, `git add tests/conftest.py && git commit`, committed everything in
the index, so `ai.py`, the CLI and the lock file landed under a message about a test fixture.
save-my-chat met the same shape (folder-add-swept-owners-file, commit-with-a-path).

## Why

`git add <paths>` adds to the index; it does not empty it first. A refused commit does not
unstage.

## What to do

- Before staging a commit's files: the index must be empty (`git diff --cached --name-only`
  prints nothing), or stop.
- After a refused commit: `git reset` (unstage), fix, then stage again by name.
- `git show --stat HEAD` after each commit.
- An unmerged issue branch can be rebuilt (`git reset --soft <base>`, `git reset`, then the
  commits again) and force-pushed with lease; a merged branch is never rewritten.
