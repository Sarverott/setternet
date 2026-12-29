## ADDED Requirements

### Requirement: Screens are served on the control network only

Every lab machine with a screen SHALL have VNC listening on `10.77.0.1` (the host on `virbr-ctl`) only.

#### Scenario: A screen on every address (hostile)
- **WHEN** an OpenTofu `graphics` block listens on `0.0.0.0`, `127.0.0.1` or the host's LAN address
- **THEN** `task check` fails

### Requirement: The bridge reaches lab screens only

A desktop SHALL open only to a `lab-*` machine whose VNC address, as the host's API reports it, is `10.77.0.1` with a port of 5900 or above; the request SHALL NOT name an address or a port.

#### Scenario: A desktop of a lab machine
- **WHEN** a member with a gate session opens the desktop of a lab machine with a screen
- **THEN** noVNC shows its screen

#### Scenario: Another port of the host (hostile)
- **WHEN** the API reports `0.0.0.0:5900`, a lab address, or a port below 5900, or the machine is not `lab-*`
- **THEN** refused, nothing is connected

#### Scenario: A hostile page (hostile)
- **WHEN** a page from another origin opens the desktop WebSocket while the member is logged in
- **THEN** the upgrade is refused
