## ADDED Requirements

### Requirement: The gate takes keys only

The SSH gate SHALL accept public keys of the types ed25519, ed25519-sk and ecdsa-sk listed for a device in the registry, and SHALL refuse passwords, keyboard-interactive logins and every other user.

#### Scenario: A listed key
- **WHEN** a member with a listed key jumps through the gate to a lab machine
- **THEN** the jump opens

#### Scenario: A password (hostile)
- **WHEN** a client offers a password for `gate-ssh`, `lab` or `root`
- **THEN** refused

### Requirement: The gate leads to the lab machines' SSH only

A session through the gate SHALL carry direct TCP channels to port 22 of the lab's machines only, and SHALL open no shell, command, terminal, remote forward, agent or socket forward.

#### Scenario: Asking for a shell (hostile)
- **WHEN** a member with a listed key logs in as `gate-ssh` or asks for a command
- **THEN** no shell or command runs on the bastion

#### Scenario: A proxy to elsewhere (hostile)
- **WHEN** a member asks the gate for a channel to `1.1.1.1:443`, `10.77.0.1:8750` or `10.88.0.20:443`
- **THEN** refused

#### Scenario: A remote forward (hostile)
- **WHEN** a member asks for `-R` on the gate
- **THEN** refused

### Requirement: Keys are added under a device, checked

`device key add <device> <public key>` SHALL accept one public key of an allowed type for a registered device, SHALL write the restrictions itself, and SHALL refuse options carried in the input.

#### Scenario: A key with smuggled options (hostile)
- **WHEN** the input is `command="sh" ssh-ed25519 AAAA...` or carries `permitopen=`
- **THEN** refused, nothing written

#### Scenario: A weak key type (hostile)
- **WHEN** the input is an `ssh-rsa` or `ssh-dss` key
- **THEN** refused

### Requirement: The gates listen on the host's loopback unless told otherwise

The host's forward SHALL listen on `127.0.0.1` by default, and on the host's WireGuard address only when `LAB_GATE_WIREGUARD=1`; `0.0.0.0`, `::` and other addresses SHALL be refused. Its target SHALL be the bastion's gate and nothing taken from input.

#### Scenario: Every address (hostile)
- **WHEN** the forward is asked to listen on `0.0.0.0`, `::` or the host's LAN address
- **THEN** refused before a socket opens

#### Scenario: A flood through the forward (hostile)
- **WHEN** one client address opens a sixth connection within a minute
- **THEN** it is closed before it reaches the bastion
