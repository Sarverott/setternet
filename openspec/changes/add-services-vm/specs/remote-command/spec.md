## ADDED Requirements

### Requirement: A host key made by the lab is known before first contact

For a machine whose host key the lab generates (`lab-services`), the key SHALL be written into `secrets/known_hosts` before the machine boots, and the first connection SHALL be checked against it like any later one.

#### Scenario: The first connection
- **WHEN** `seiaic-techlab ssh run services -- true` runs for the first time
- **THEN** it succeeds without `ssh trust`

#### Scenario: Another machine answers at the address (hostile)
- **WHEN** a machine with a different host key answers at `10.88.0.20`
- **THEN** refused as a changed host key, and `ssh trust` is not offered
