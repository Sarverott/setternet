# A probe without a disk used up the overlay's first boot

- **Met:** 2026-12-28, phase 1, debugging ubus-etc-0700.
- **Topic:** [lab](../solutions/lab.md)

## What happened

A probe VM started on the gateway's overlay ran OpenWrt's first boot (uci-defaults), which deletes itself. The real gateway then booted without its settings.

## Why

uci-defaults run once per disk. The overlay was not made again because nothing in the plan had changed.

## What to do

- `replace_triggered_by`: a new base image makes a new overlay, a new overlay a new domain.
- Never boot anything else on a lab overlay; make a copy for probes.
