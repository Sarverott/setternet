# Writing the docs

Plain, legitimate Markdown that renders the same on GitHub, in an editor and in a terminal.
Mess in the docs makes a project wobbly; these rules are checked by
`tests/test_docs_style.py` on every commit.

## Rules

1. **No arrows in text.** A flow is written as a sentence ("from lan to vpn"), a numbered
   list, a table, or a Mermaid diagram. Not `→`, `->` or `=>`.
2. **No drawings made of characters.** No box-drawing characters and no ASCII art. A picture
   is a ` ```mermaid ` block; GitHub renders it, and a reader without Mermaid still reads
   its labels.
3. **Every relative link resolves.** The test opens each one.
4. **One topic per page**, in `docs/<chapter>/<topic>.md`; the index is
   [docs/README.md](../README.md); a word of the project gets its page in
   [docs/glossary/](../glossary/README.md).
5. **Tables for comparisons, lists for steps.** A table row is one thing; a step is one action.
6. **Code and paths in backticks**: `task lab:up`, `services/network/main.tf`.
7. **Say what is not done.** A page that describes a plan says so; what was not verified
   goes to `docs/.agents/NOTES.md`.

## Kept as written

Not checked, as they are other people's words or made by a tool: scrapnotes
(`docs/devlog/scrapnote-*`), the owner's words (`docs/changelog/`), `CHANGELOG.md`
(commitizen), and the owner's lowercase `readme.md` drafts.

## Diagrams

```mermaid
flowchart LR
    a["a node: what it is"] -->|"what goes between"| b["another node"]
```

- Labels in double quotes; `<br/>` for a second line.
- `-->` for a flow, `---` for a link without direction, `===` for the one that matters most,
  `-.-` for one that is used only sometimes.
