# Design: the device registry

## Context

The gates (changes `add-ssh-gate`, `add-web-gate`) admit devices; WireGuard (Q2) connects
them to the host. Both need one list of devices with their keys.

## Decisions

### One name, one pattern

`setternet-[HPLMCRA][1-9][0-9]{0,3}`: the kind letter Sett chose and a number without leading
zeros. A number once used is never given again (Sett's phone is P19 because earlier numbers
went to an Android farm); `remove` keeps the record as revoked, so the number stays taken.

### A record per device, in the vault

`/srv/vault/devices/<name>.json` on the bastion (`add-bastion`): kind, number, added,
revoked (or null), the WireGuard public key, the SHA-256 of the device certificate, the SSH
public keys listed for it. Plain JSON, one file per device: stupid simple to read and diff.

### Private keys leave the lab

`device add` makes the WireGuard key pair and the device certificate, writes a bundle (the
WireGuard config with its private key, the `.p12` with a passphrase printed once) to the
member's terminal or a file under `data/devices/` (gitignored, 0600), and deletes it from the
lab after `device handed <name>` or after 24 hours. The lab keeps public keys and
fingerprints only.

*Not taken:* keeping every device's private keys in the vault "in case". A vault taken
would then hold every device's identity.

### Revocation is one command

`device remove <name>`: the record marked revoked; the certificate's fingerprint leaves the
web gate's list; the WireGuard peer leaves the host's peer list (the lines are regenerated);
the SSH keys under that name leave the SSH gate's list. Each list is regenerated from the
records, never edited by hand.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a device presents another's identity | gates | certificate fingerprint and WireGuard key per device, compared to its record |
| a lost device keeps access | gates, WireGuard | `remove` revokes certificate, peer and SSH keys together |
| a reused number confuses records | names | numbers never given twice; revoked records kept |
| private keys left in the lab | the vault | bundles deleted after hand-over or 24 h; only public parts kept |
| a name that breaks files or commands | `<name>` | the pattern; checked before any path or argument is built |

## Risks

- A bundle on the member's terminal is as safe as that terminal; the docs say to move it
  to the device directly (QR code for the phone's WireGuard app).
