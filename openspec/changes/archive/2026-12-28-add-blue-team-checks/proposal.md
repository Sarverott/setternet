# The blue team's checks, tried with red-team samples

## Why

Each part checks its own inputs. A shared corpus of hostile inputs, a static scan and a secret scan make sure no part forgets, and keep proving it on every commit.

## What Changes

- `tests/redteam/`: a corpus of hostile inputs (command injection, option injection, path traversal, SSRF addresses, header injection, oversized values) and tests that throw it at every checker.
- `seiaic_techlab/guard.py`: the shared checks (names, paths below a root, URLs and addresses, quoting, secret filtering), used by every part.
- bandit (Python's static security scan) in `task check`; `task secrets:scan` runs a secret scanner over the history.

## Capabilities

### New Capabilities

- `blue-team-checks`: Shared input checks, proven by red-team samples, scanned on every commit.

### Modified Capabilities

None.

## Out of scope

Fuzzing (later), the lab's network attacks (net-check already proves the kill-switch).

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
