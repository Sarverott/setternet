# BRAINSTORM: open questions

Questions for the owner, `## Q<n>. <title>`, each with a *Lean:* (what the
agent would pick). Answer in [ORDERS.md](ORDERS.md) (or in the chat).

Q1-Q6 were answered (changelog phase 1).

## Q7. On which branch `task bump` runs

Q6 settled where the version lives (bos.json), not when it moves. `task bump`
(commitizen) commits and tags on the branch it runs on: `revision` (the loop's
minor bump today), `releasing`, or `master` after the release merge?

*Lean:* on `releasing`, right before its pull request to `master`, so `master`
gets the tag with the release.
