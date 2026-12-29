# Tasks

## 1. Records

- [ ] 1.1 `seiaic_techlab/devices.py`: the name pattern, records in the vault, numbers never reused
- [ ] 1.2 `device add`: WireGuard key pair, device certificate from the device CA, the bundle (QR code for phones), deletion after hand-over or 24 h
- [ ] 1.3 `device remove|list|show`; the gates' lists and WireGuard peer lines regenerated from the records

## 2. Verification

- [ ] 2.1 Red-team samples: names `setternet-X1`, `setternet-P0`, `setternet-P01`, `setternet-P19/../x`, `setternet-L5;id`, a reused number; a revoked device's certificate at the web gate; a bundle older than 24 h still on disk
- [ ] 2.2 `task check` passes
- [ ] 2.3 Docs: `docs/lab/devices.md`, a glossary page (device name), AGENTS.md
