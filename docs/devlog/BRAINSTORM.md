# BRAINSTORM: open questions

Questions for the owner, `## Q<n>. <title>`, each with a *Lean:* (what the
agent would pick). Answer in [ORDERS.md](ORDERS.md) (or in the chat).

Q1 (licence) and the first stack were answered (changelog phase 1).

## Q2. Chromebook to the home host

Left open by the gist's conversation: on the road, does the 4 GB Chromebook
reach the host by a personal WireGuard (or Tailscale) tunnel into the host,
or by SSH port forwarding to `desktop.lab.internal`?

*Lean:* a personal WireGuard tunnel into the host, separate from the
corporate one; SSH forwarding as the fallback.

## Q3. Where Logseq lives

Also left open there: Logseq inside the Parrot OS VM, its graph backed up to
the lab's Gitea, or a self-hosted web container next to Wiki.js?

*Lean:* inside Parrot OS, the graph as a git repository in Gitea.

## Q4. Setternet, BOS and Skriptonus: who does what

The README asks how Skriptonus can be reshaped for the `Skriptonus-BOS-Setternet`
trio. Is the setternet a separate program that uses BOS, or a model inside the
BOS core (`bos setternet ...`) with this repository as its servers and clients?

*Lean:* after milestone 1; then a model in the core for what one host knows
about itself (`.BOS/setup/setternet/`) and this repository for what runs
between hosts.

## Q5. Agents committing here

`.github/AUTHORS` lists only the commits' entities. Should Cleo (and Jarvis)
be confirmed here as in P-jol-roll, working through `dev-Cleo/<category>/<title>`
→ `dev/Cleo`?

*Lean:* yes, the same rules as P-jol-roll; `bos.json` already has a feeder for `dev-Cleo/*`.

## Q6. Where versions are bumped

`task bump` (commitizen) commits and tags on whatever branch it runs. Which
branch: `revision` (the loop's minor bump today), `releasing`, or `master`
after the release merge? And should commits on `master`/`development` be
refused by the pre-commit hook, bumps aside?

*Lean:* bump on `releasing` right before the pull request to `master`, so
`master` gets the tag with the release; refuse direct commits on `master`.
