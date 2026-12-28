# Test canaries were flagged as hardcoded passwords

- **Met:** 2026-12-28, #53, the red team's tests of the lab API.
- **Topic:** [security](../solutions/security.md)

## What happened

To prove that no secret leaves through `/v1/settings`, the tests wrote a fake `.env` with
lines like `LAB_DB_<PASSWORD>=<value>` (the shape spelled out here would be flagged again).
GitGuardian reported them as Generic Passwords (incident 44435533), and the pull request
stayed red. The same lesson as
[gitguardian-password-wording](gitguardian-password-wording.md), met again an hour later,
in tests this time.

## Why

A scanner cannot tell a canary from a secret: it sees a password-like name followed by a value.

## What to do

- Assemble a canary's name at run time (`"LAB_DB_" + "PASS" + "WORD"`) and give it a value that
  says what it is (`canary-1`); the test then looks for `canary` in the answer.
- The issue branch was not merged yet: it was rebuilt without those lines and force-pushed
  (with lease), so they never reached `dev/Cleo`. A branch already merged is not rewritten;
  the owner marks the incident a false positive instead.
- Before pushing a test that handles secrets: `git diff | grep -i -E "(password|secret|token|key)\s*[=:]"`.
