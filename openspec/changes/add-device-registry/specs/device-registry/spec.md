## ADDED Requirements

### Requirement: Devices have names of one pattern

A device name SHALL match `setternet-[HPLMCRA][1-9][0-9]{0,3}`, and a number once given SHALL NOT be given again for the same kind.

#### Scenario: A valid name
- **WHEN** `device add setternet-L5` runs
- **THEN** a record for a laptop number 5 is made

#### Scenario: A hostile name (hostile)
- **WHEN** the name is `setternet-X1`, `setternet-P01`, `setternet-P19/../x` or `setternet-L5;id`
- **THEN** refused before any file or command is touched

#### Scenario: A reused number (hostile)
- **WHEN** `setternet-P3` was revoked and is added again
- **THEN** refused

### Requirement: Each device gets its own keys and the lab keeps only public parts

`device add` SHALL make a WireGuard key pair and a device certificate for the device, hand the private parts over once, and keep only public keys and fingerprints.

#### Scenario: After hand-over
- **WHEN** the bundle was handed over or 24 hours passed
- **THEN** no private key of the device remains in the lab

### Requirement: Removing a device cuts it off everywhere

`device remove <name>` SHALL revoke the device's certificate at the web gate, its WireGuard peer and its SSH keys at the SSH gate.

#### Scenario: A revoked device (hostile)
- **WHEN** a removed device presents its certificate or SSH key
- **THEN** it is refused at both gates
