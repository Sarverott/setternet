# The devlog: plans, questions, decisions

`docs/devlog/` keeps the talk between the owner and the members, and the plan it gives.
Its own [README](../devlog/README.md) is the reference; in short:

| Want to... | Write in |
| ---------- | -------- |
| know why the project exists | [VISION.md](../devlog/VISION.md) |
| see the milestones and phases | [ROADMAP.md](../devlog/ROADMAP.md) |
| see what is done and what is next | [TODO.md](../devlog/TODO.md), or `task devlog:state` |
| ask the owner something | [BRAINSTORM.md](../devlog/BRAINSTORM.md): `## Q<n>. <title>` with a *Lean:* |
| answer as the owner | [ORDERS.md](../devlog/ORDERS.md), below its line |
| ask for something as the owner | [INQUIRIES.md](../devlog/INQUIRIES.md), below its line |
| sketch an idea | a scrapnote: `task devlog:scrapnote -- "<title>"` |

Once acted on, the owner's words move word for word into
[docs/changelog/](../changelog/), each with its **Decision:**, and ORDERS and INQUIRIES go
back to their header. A lowercase `readme.md` anywhere is the owner's draft of a feature,
which becomes an issue.
