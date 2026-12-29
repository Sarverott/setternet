# A pty serial console broke the apply: "inconsistent result after apply"

- **Met:** 2026-12-28, #33, the ssh console mode.
- **Topic:** [lab](../solutions/lab.md)

## What happened

With `source = { pty = { path = "" } }` the domains were made, but tofu failed: "Provider produced inconsistent result after apply", and every plan after it wanted a change.

## Why

libvirt picks the pty itself (`/dev/pts/N`) and writes it back into the live XML; the provider compares it with the empty path of the config. `path` is required in the provider's schema, so it cannot be left out.

## What to do

- Leave the serial's `source` out (`null`): libvirt makes it a pty, and the provider has nothing to compare.
- `virsh console` opens only pty consoles (a unix socket gives "character device serial0 is not using a PTY").
- After any apply, `tofu plan -detailed-exitcode` must exit 0.
