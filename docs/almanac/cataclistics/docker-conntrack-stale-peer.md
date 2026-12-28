# A new test peer was not found by the old tunnel

- **Met:** 2026-12-28, #25, the test peer recreated.
- **Topic:** [lab](../solutions/lab.md)

## What happened

After `docker compose up` made a new peer container, the gateway's tunnel stayed down.

## Why

Docker's conntrack entry for the gateway's UDP flow still pointed at the removed container; the 25 s keepalives kept it from expiring.

## What to do

- `task lab:peer` runs `ifup wg0` on the gateway: a new source port, a new flow.
- The same may bite a real upstream that sits behind Docker on another host.
