# Planning with OpenSpec

A part of the lab is planned before it is built (draft 3: architecture before code). The
plans live in [openspec/](../../openspec/), in the format of
[OpenSpec](https://github.com/Fission-AI/OpenSpec).

| Where | What |
| ----- | ---- |
| `openspec/config.yaml` | the rules every plan respects: blue team first, red-team samples, offline tests, optional extras |
| `openspec/specs/<capability>/spec.md` | what is built: requirements (SHALL) with scenarios (WHEN, THEN) |
| `openspec/changes/<change>/` | what is planned: `proposal.md` (why, what, out of scope), `design.md` (threats, decisions), `tasks.md`, and the spec's new requirements in `specs/` |
| `openspec/changes/archive/` | changes that were built; their requirements moved into `specs/` |

## The way of a change

1. **Proposed.** A change folder with its proposal, design and spec. `task spec:validate`
   checks the format.
2. **Built.** An issue and its branch, as always ([issues-branches-prs.md](issues-branches-prs.md)).
   Each task of `tasks.md` is ticked as it is done. Every hostile scenario of the spec gets
   a red-team sample in `tests/`.
3. **Archived.** When the pull request lands in `dev/<MEMBER>`,
   `npx openspec archive <change>` moves its requirements into `openspec/specs/`.

## Commands

| Command | What it does |
| ------- | ------------ |
| `task spec:list` | the changes in progress and the specs |
| `task spec:show -- <name>` | one change or spec |
| `task spec:validate` | every change and spec checked strictly |

## Planned now

The control plane of [draft 3](../concept/draft-3.md): remote commands, the lab API,
containers, the AI bridge, the MCP server, the browser, the Android bridge, and the blue
team's shared checks.
