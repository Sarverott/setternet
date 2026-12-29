# The seed's volume broke the apply: "was raw, but now iso"

- **Met:** 2026-12-29, #83, the first `task lab:up` with lab-services.
- **Topic:** [lab](../solutions/lab.md)

## What happened

`tofu apply` stopped with "Provider produced inconsistent result after apply ...
.target.format.type: was cty.StringVal("raw"), but now cty.StringVal("iso")" for the cloud-init
seed's volume.

## Why

libvirt looks at the file it is given and reports an ISO image as `iso`, whatever the
configuration said. The provider then sees its own value changed.

## What to do

Declare the seed's volume with `target = { format = { type = "iso" } }`
(`services/services-vm/main.tf`). The machine still attaches it as a read-only CD with the
`raw` driver.
