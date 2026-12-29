## ADDED Requirements

### Requirement: The bastion is the jump

Once `lab-bastion` exists, remote commands SHALL reach lab machines by jumping through it, with the same key and pinned host keys; the gateway jump SHALL remain only to bring the bastion up.

#### Scenario: A command to the services VM
- **WHEN** `ssh run services -- true` runs and the bastion is up
- **THEN** the connection goes through `10.77.0.10`

#### Scenario: An impostor bastion (hostile)
- **WHEN** a machine with another host key answers at `10.77.0.10`
- **THEN** refused as a changed host key
