# Design: the blue team's checks, tried with red-team samples

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a part forgets a check | new code | shared guard functions; the corpus runs against each |
| a secret committed | commits | GitGuardian on PRs, a local secret scan, `secrets/` ignored |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
