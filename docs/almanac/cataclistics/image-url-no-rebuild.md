# A rebuilt image did not make new machines

- **Met:** 2026-12-28, #36, switching the console mode on a running lab.
- **Topic:** [lab](../solutions/lab.md)

## What happened

The images were built again, but `tofu apply` changed nothing: the machines kept their old first boot.

## Why

The base volume knows its image only by its `file://` URL, which stays the same when the file's content changes.

## What to do

- `terraform_data.image` holds each image's `filesha256`; the base volume is `replace_triggered_by` it.
- After a rebuild, the plan must show the volumes replaced; if it shows nothing, the trigger is missing.
