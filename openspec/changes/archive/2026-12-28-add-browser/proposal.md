# A headless Chromium for the lab's own pages, through Puppeteer

## Why

The services of phase 2 and 3 are web pages (Traefik's dashboard, Gitea, Wiki.js). Checking them needs a real browser; Puppeteer drives the host's Chromium.

## What Changes

- `puppeteer-core` (no bundled browser) in package.json; `scripts/browser/snapshot.mjs <url>` opens a page headless and saves a screenshot and the title.
- Allowed URLs only: `http(s)` to localhost, 127.0.0.1 and `*.lab.internal`; downloads off; a fresh profile each run.
- `task browser:snapshot -- <url>`.

## Capabilities

### New Capabilities

- `lab-browser`: Snapshots of the lab's own web pages in a headless Chromium.

### Modified Capabilities

None.

## Out of scope

Crawling, logging into services (later, with secrets/), the public internet.

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
