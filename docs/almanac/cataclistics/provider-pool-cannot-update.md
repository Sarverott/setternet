# "Storage pools cannot be updated"

- **Met:** 2026-12-28, phase 1, moving the pool under /var/lib/libvirt/images.
- **Topic:** [lab](../solutions/lab.md)

## What happened

`tofu apply` stopped with `Storage pools cannot be updated` after the pool's path changed.

## Why

The provider (dmacvicar/libvirt 0.9.9) has no update for pools and does not plan a replacement either.

## What to do

- `task lab:down`, then `task lab:up`.
- A change of a pool's attributes is a new lab, not an update.
