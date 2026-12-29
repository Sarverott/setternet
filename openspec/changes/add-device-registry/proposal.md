# The device registry: every device named, fingerprinted, with its own keys

## Why

Sett decided (Q13, changelog phase 4) that every device has its own name
(`setternet-H1` the PC, `setternet-P19` the phone, `setternet-L5` the ThinkPad, ...), is
fingerprinted, and gets its own WireGuard key and encryption keys. The gates need to know a
device before they let it in, and a lost device must be cut off alone, without touching
the others.

## What Changes

- Device names `setternet-<kind><number>`: `H` PC or host, `P` phone, `L` laptop, `M` maker
  machine, `C` paper printer, `R` router or other networking, `A` storage.
- `seiaic-techlab device add|remove|list|show <name>`: a record per device in the bastion's
  vault, with its kind, the date, its WireGuard public key and its certificate's fingerprint.
- For each device: a WireGuard key pair (the private key handed over once, then deleted
  from the lab) and a device certificate from the device CA (`.p12` for the web gate).
- `remove` revokes everything at once: the certificate's fingerprint, the WireGuard peer,
  the SSH keys listed under that name.

## Capabilities

### New Capabilities

- `device-registry`: The lab knows every device by its name and fingerprints, and cuts one
  off without touching the others.

### Modified Capabilities

None.

## Out of scope

Configuring the WireGuard server on the host (Q2's tunnel; this change makes the keys and the
peer lines); devices that cannot hold a certificate (printers, storage) get a name and a
WireGuard key only; TOTP and FIDO (Q13: later).

## Impact

`seiaic_techlab/{devices,cli}.py`, the device CA (`scripts/lab-secrets.sh`), the vault on the
bastion (change `add-bastion`), tests and red-team samples, `docs/lab/devices.md`, a glossary
page (device name), AGENTS.md.

Threats it stands against: a device impersonating another, a lost device that keeps its
access, private keys left in the lab, names that break files or commands.
