# lab-bastion offered three host keys besides the pinned one

- **Met:** 2026-12-29, #86, lab-bastion's first boot.
- **Topic:** [security](../solutions/security.md)

## What happened

The seed installs one host key, ed25519, made on the host and pinned before the boot. The
bastion still had RSA, ECDSA and ML-DSA host keys in `/etc/ssh/`, and sshd offered them all.

## Why

Alpine's OpenRC script for sshd runs `ssh-keygen -A` at every start, which makes every
missing type. (cloud-init's own `ssh_genkeytypes: []` was also refused by its schema.)

## Why it mattered

A client that pins ed25519 still asks for ed25519 (paramiko, OpenSSH), so nothing was
accepted unchecked. But a machine should have one identity: a client with no pinned key, or
one that prefers another type, would be shown a key nobody checked.

## What to do

`HostKey /etc/ssh/ssh_host_ed25519_key` as the only host key in sshd's configuration, and
`sshd_disable_keygen="yes"` in `/etc/conf.d/sshd`. Both are in
`scripts/builders/alpine/`, and tests/test_bastion.py checks them. In the seed,
`ssh_genkeytypes: [ed25519]` (the given key is kept, none is made).
