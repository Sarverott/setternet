# Issues, branches, pull requests

Every change travels the same road, so anyone can see where any piece of work is.

```mermaid
flowchart LR
    issue["issue<br/>feature, bug, request or inquiry"]
    branch["dev-&lt;MEMBER&gt;/&lt;category&gt;/&lt;short-title&gt;<br/>a commit per change"]
    member["dev/&lt;MEMBER&gt;<br/>a pull request per issue"]
    dev["development<br/>the member's branch lands"]
    loop["revision, testing, releasing, master<br/>the BOS craft loop"]
    issue --> branch --> member --> dev --> loop
```

## Step by step

1. **An issue, with exactly one label**: `feature` (a new ability), `bug` (something does
   not work as it should), `request` (a change someone asks for), `inquiry` (a question to
   settle before building). Templates: `.github/ISSUE_TEMPLATE/`.
2. **Its branch**: `task issue:start -- <n>` makes `dev-<MEMBER>/<category>/<title>` from
   `dev/<MEMBER>` (made from `development` if missing) and links it to the issue.
   `task issue:new -- feature "<title>"` opens the issue and starts the branch at once.
3. **One commit per change**, with a conventional message: `type(scope): subject`, e.g.
   `fix(network): the test peer only on virbr-wan`. The `commit-msg` hook checks it
   (commitizen); `task commit` asks for one step by step. Never `--no-verify`.
4. **One pull request**: `task issue:pr` pushes the branch and opens the pull request into
   `dev/<MEMBER>`, with `Closes #<n>`.
5. **`dev/<MEMBER>` lands in `development`** by its own pull request, once a batch is in.
   Before starting new work, take `development` into your `dev/<MEMBER>`.

"Closes #n" closes an issue automatically only when the change reaches `master` (the
default branch); until then the issue is closed by hand when its pull request is merged.

## The checks

| When | What | Where |
| ---- | ---- | ----- |
| every commit | the message (commitizen) | `.husky/commit-msg` |
| every commit | `task check`: branch name, standard anatomy, one version everywhere, tests | `.husky/pre-commit` |
| every push | the branch's name | `.husky/pre-push` |
| every pull request | `task check`, the messages of all its commits, and that it goes into the right base (an issue branch only into its `dev/<MEMBER>`) | `.github/workflows/checks.yml` |
| every pull request | secrets in the diff | GitGuardian |

## Names

- a **member** is a person or an AI listed in `.github/AUTHORS`; only members commit;
- `<MEMBER>` comes from `git config bos.member` (set by `task init MEMBER=<name>`);
- branch titles are the issue's title, lower case, cut at 48 characters — shorter issue
  titles make nicer branches.

The rules for AI agents: [AGENTS.md](../../AGENTS.md). For people: [CONTRIBUTING.md](../../.github/CONTRIBUTING.md).
