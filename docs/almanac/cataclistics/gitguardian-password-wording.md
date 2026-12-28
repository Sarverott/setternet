# GitGuardian took a task description for a password

- **Met:** 2026-12-28, #38, the PR of the console modes.
- **Topic:** [security](../solutions/security.md)

## What happened

GitGuardian reported a Generic Password in `services/Taskfile.yml`: the description of `lab:console` read `password: 127.0.0.1 + root's password`. The landing PR stayed red after the rewording, as the old commit was still in its history.

## Why

Generic detectors match `password: <value>` shapes in any text.

## What to do

- Never write `password: <something>` or `password=<something>` in the repository; write "the password is in <path>".
- A false positive is marked in the GitGuardian dashboard by the owner (incident 44432272 was); history is not rewritten for it.
- Check the real secret is absent: `git log --all -p | grep -F -- "$(cat secrets/<file>)"` prints nothing.
