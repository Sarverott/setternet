## ADDED Requirements

### Requirement: The bastion is the jump

Remote commands SHALL reach the lab's machines on `virbr-lab` by jumping through `lab-bastion`, with the same key and pinned host keys. The host SHALL reach the bastion directly on `virbr-ctl`, its host key pinned before its first boot; the gateway SHALL stay reachable from the host over `virbr-wan` only, as the way in when the bastion is down.

#### Scenario: A command to the services VM
- **WHEN** `ssh run services -- true` runs and the bastion is up
- **THEN** the connection goes through `10.77.0.10`

#### Scenario: The first connection to the bastion
- **WHEN** the bastion has just been made and `ssh run bastion -- true` runs
- **THEN** its host key is checked against the one pinned by `task lab:secrets`, with no trust step

#### Scenario: An impostor bastion (hostile)
- **WHEN** a machine with another host key answers at `10.77.0.10`
- **THEN** refused as a changed host key
