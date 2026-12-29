## ADDED Requirements

### Requirement: Terminals reach the lab's machines only

A terminal SHALL open only to a machine of the lab's SSH targets other than the bastion, over the remote-command capability; the gate SHALL NOT start any local process for a terminal.

#### Scenario: A terminal to the services VM
- **WHEN** a member with a gate session opens a terminal to `services`
- **THEN** a shell for `lab` on `lab-services` answers in the browser

#### Scenario: The host itself (hostile)
- **WHEN** the machine asked for is `host`, `local`, `localhost`, `bastion`, `../bin/sh` or `--help`
- **THEN** 404, and nothing starts on the bastion or the host

### Requirement: Only the member's own page opens a terminal

The WebSocket upgrade SHALL require the session cookie, the gate's own `Origin` and an unused ticket issued less than 30 seconds earlier.

#### Scenario: A hostile page (hostile)
- **WHEN** a page from another origin opens the WebSocket while the member is logged in
- **THEN** the upgrade is refused

#### Scenario: A reused ticket (hostile)
- **WHEN** a ticket is presented a second time
- **THEN** the upgrade is refused

### Requirement: Terminals are bounded

Frames SHALL be at most 64 KiB; the only control message SHALL be a resize within 1-500 columns and 1-200 rows; a device SHALL hold at most two terminals; a terminal SHALL close after 15 minutes without input.

#### Scenario: A huge frame (hostile)
- **WHEN** a frame of 1 MiB arrives
- **THEN** the terminal closes

#### Scenario: A malformed control message (hostile)
- **WHEN** a text frame is not a valid resize
- **THEN** the terminal closes

### Requirement: Logs carry no keystrokes

The gate SHALL log each terminal's open and close with time, device, machine and byte counts, and SHALL NOT log input or output.

#### Scenario: A secret typed in a terminal (hostile)
- **WHEN** a member types a secret and the gate's logs are searched for it
- **THEN** it is not found
