# Remote command

## Purpose

Commands on the lab's machines over SSH with the lab's key only, host keys pinned, arguments
quoted, and every call bounded.

## Requirements

### Requirement: Commands run with the lab's key only

The remote-command capability SHALL authenticate with `secrets/lab_ed25519` only and SHALL never offer a password or an agent's keys.

#### Scenario: No lab key
- **WHEN** `secrets/lab_ed25519` is missing
- **THEN** the command fails before any connection and names `task lab:secrets`

### Requirement: Host keys are pinned

A machine's host key SHALL be compared with `secrets/known_hosts`. An unknown key SHALL be refused unless the member runs `ssh trust`; a changed key SHALL always be refused.

#### Scenario: A changed host key (hostile)
- **WHEN** the gateway answers with a key that differs from the pinned one
- **THEN** the connection is closed before authentication and the error says the key changed

#### Scenario: First contact
- **WHEN** no key is pinned for the gateway
- **THEN** `ssh run` refuses; `ssh trust gateway` shows the fingerprint and records it

### Requirement: Arguments are never a shell string

A command SHALL be given as a list of arguments, each quoted for the remote shell, so no argument can start another command.

#### Scenario: An argument carrying a command (hostile)
- **WHEN** an argument is `x; rm -rf /`
- **THEN** the remote command receives it as one literal argument

### Requirement: Every call is bounded

Each call SHALL have a timeout (default 30 s) and an output cap (default 1 MiB); past either it SHALL stop and say which.

#### Scenario: Endless output (hostile)
- **WHEN** a command prints without end
- **THEN** the call stops at the cap and reports it

### Requirement: A host key made by the lab is known before first contact

For a machine whose host key the lab generates (`lab-services`), the key SHALL be written into `secrets/known_hosts` before the machine boots, and the first connection SHALL be checked against it like any later one.

#### Scenario: The first connection
- **WHEN** `seiaic-techlab ssh run services -- true` runs for the first time
- **THEN** it succeeds without `ssh trust`

#### Scenario: Another machine answers at the address (hostile)
- **WHEN** a machine with a different host key answers at `10.88.0.20`
- **THEN** refused as a changed host key, and `ssh trust` is not offered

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
