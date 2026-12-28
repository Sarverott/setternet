# devlog

The talk between the owner and the agents, and the plan it produces. The
standard look of a BOS project's `docs/devlog/`, the same as in P-jol-roll and
in the BOS core.

| File | What it holds | Who writes it |
| ---- | ------------- | ------------- |
| `VISION.md` | why: the trio BOS-Setternet-Skriptonus, the lore, the principles | agents, from the owner's words |
| `ROADMAP.md` | milestones: 1 = the gist's dev lab (MVP), later = the older drafts | agents, from the owner's words |
| `TODO.md` | the checklist: `## Phase <n>: <title>`, then `- [ ]` / `- [x]` items | agents tick items in the commit that finishes them |
| `BRAINSTORM.md` | open questions `## Q<n>. <title>`, each with a *Lean:* | agents ask, the owner decides |
| `ORDERS.md` | the owner's decisions, below its `---` | **owner**; agents empty it |
| `INQUIRIES.md` | the owner's requests in their own words, below its `---` | **owner**; agents empty it |
| `STATE.md` | where the project stands; `task devlog:state`, not kept in git | the BOS core |
| lowercase `readme.md` anywhere | the owner's draft of a feature; adopted into TODO.md and an issue each | **owner** |
| `scrapnote-<UNIXUSAT>.<name>.md` | notes and drafts not sorted yet; UNIXUSAT is the note's birth in Unix milliseconds (`task devlog:scrapnote`) | anyone; the owner's are never rewritten |

## How a batch moves

1. The owner answers below `---` in ORDERS.md and asks below `---` in
   INQUIRIES.md (or in the chat).
2. An agent turns an inquiry into the plan (TODO.md).
3. Answered `Q<n>` leave BRAINSTORM.md; the owner's words are kept word for
   word in `docs/changelog/phase-<n>.md` (created with the first phase closed),
   with their **Decision:**. ORDERS.md and INQUIRIES.md go back to their header.
4. Then the work, one step per commit on `dev/<name>`, each ticking its item.
