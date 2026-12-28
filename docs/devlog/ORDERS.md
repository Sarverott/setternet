# ORDERS: the owner's decisions

The owner's answers to `Q<n>` of [BRAINSTORM.md](BRAINSTORM.md), each under
`### Q<n>`, written below the line. Agents move them word for word into the
changelog and leave this file with its header only.

---

# Q7

as semver has that pattern: `vX.Y.Z`
- bump `Z` every PR is merged to `development`
- bump `Y` when something lands to `master`
- bump `X` when milestone of repo is reached _(one or more repos integrates behaviour related with github repo automation - we want it here also)_
- every bump should lounch release creation and it can be handled by pushing into `releasing` branch that is lounching event of that job in github workflow