# The boot stopped at "procd: - ubus -"

- **Met:** 2026-12-28, phase 1, the first gateway image with keys inside.
- **Topic:** [lab](../solutions/lab.md)

## What happened

The gateway booted to `procd: - ubus -` and stopped; the console gave no shell.

## Why

build.sh had run `chmod -R go-rwx` on the Image Builder's `files/` to protect the keys. The Image Builder copies modes into the image: `/etc` became 0700 and ubusd, which runs as its own user, could not read it. Found by comparing with the stock image (its sha256 verified).

## What to do

- Directories of `files/` are 0755; only the file with keys is 0600 (it is deleted after the first boot).
- Keys stay private on the host through the build's own `mktemp -d` (0700).
- When an image does not boot, compare with the stock image of the same version first.
