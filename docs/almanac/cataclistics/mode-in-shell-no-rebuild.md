# A setting given only in the shell did not rebuild the images

- **Met:** 2026-12-28, #33, `LAB_CONSOLE_MODE=password task lab:up` then `task lab:up`.
- **Topic:** [lab](../solutions/lab.md)

## What happened

The second run used the password-mode images in ssh mode: the consoles asked for a login.

## Why

Task decides whether `images` is up to date from the checksums of its `sources`, which are files. A variable of the shell is not a file.

## What to do

- `seiaic-techlab config stamp data/images/.settings` writes the effective settings, only when they changed; `images` watches that file.
- Anything a build depends on must be in a file the build watches.
