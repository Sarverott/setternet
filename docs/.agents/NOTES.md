# Agents' notes

Agents write here; the owner reads. Findings, and what was not verified.

## 2026-12-28 — Cleo, BOS anatomy

- Taken from P-jol-roll: the loop of `.github/bos.json` (no mirrors yet), the
  devlog's look, `CODE_OF_CONDUCT.md`.
- `bos project authors --dryRun` found two addresses of Sett in the commits
  (`sett@sarverott.com` and another); `AUTHORS` holds only the first, as in P-jol-roll.
- `versioning.commits` bumps a patch per commit on `dev/*`, but there is no
  file holding a version yet (no `package.json`). Comes with Q2.
- `src/`, `data/`, `tools/` were empty and so not in git; `src/` and `tests/`
  got a README to exist.
- Not verified: `task status` / `task flow` through npm (`@next`); checked
  with the bos-skillset's pinned core (1.11.0).

## 2026-12-28 — Cleo, uv + commitizen + issue flow

- The licence is MIT (the gist), not the Apache 2.0 that was in history.
- `cz bump` was tried on a throwaway copy: one `feat:` commit took
  0.1.0 → 0.2.0 in pyproject.toml, uv.lock, package.json and `__init__.py`,
  wrote CHANGELOG.md and tagged `v0.2.0`. Not run here: the history has no
  conventional commits yet, so the first bump waits for some.
- The BOS core reads `feeders` only from 1.15 (npm `latest` 1.15.9);
  bos-skillset's pinned 1.11.0, the core checkout's `dist/` and npm `next`
  (1.8.0) do not. The Taskfiles now take `@latest`.
- `versioning.commits` (a patch on every `dev/*` commit) was removed from
  `bos.json`: commitizen bumps from the messages instead (Q6).
- "opSor goods" read as open-source goods (the gist's zero-licence-friction
  choices). To be corrected if it means something else.
- Not verified: `task issue:new` / `issue:start` / `issue:pr` and
  `task github:labels` against GitHub (they write there; the owner starts them).

## 2026-12-28 — Cleo, scrapnotes, VISION, Q6

- The drafts' names come from their birth time (`stat %w`, nanoseconds cut to
  milliseconds), e.g. `rawdraft-1.md` born 2026-10-15 22:47:59.726 +0200 →
  `scrapnote-1792097279726.rawdraft-1.md`. Its own header says "22:48", so
  the birth time is the real one, not a checkout's. `git mv` keeps the inode.
- The BOS core (1.15.9) does not know `versioning.numbers`; only setternet's
  commitizen provider and `task version` read it. When the core learns it, the
  provider can call `bos` instead. A note for the core could go to
  `NOTES-for-repositories.md` once the field's shape is settled.
- `cz bump` through the `bos` provider was tried on a throwaway copy: one
  `feat:` commit → `"numbers":[0, 2, 0]` in bos.json (only the array is
  rewritten), and 0.2.0 in the four other places, tag `v0.2.0`.

## 2026-12-28 — Cleo, #17 setup scripts

- Tried here without sudo: `task setup DRY_RUN=1` (every command printed,
  none run), `task setup:check` (tofu, virsh, groups missing; `/dev/kvm` and
  QEMU 10.2.1 already there), `task setup:install:opentofu` refused as
  internal. shellcheck clean. The real install is the owner's (sudo).
- Package names checked with `apt-cache policy` on Ubuntu 26.04: `qemu-kvm`
  is gone there, `qemu-system-x86` replaces it. `genisoimage` is for the
  libvirt provider's cloud-init disks — to verify against the provider's
  version when #10 starts.
- `task setup` belongs to the host now (the include); the clone's own setup
  (uv sync, npm ci) moved to `task init`.
