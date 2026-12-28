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
