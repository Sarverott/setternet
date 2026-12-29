## ADDED Requirements

### Requirement: The gate takes keys only

The SSH gate SHALL accept public keys of the types ed25519, ed25519-sk and ecdsa-sk listed for `labgate`, and SHALL refuse passwords, keyboard-interactive logins and every other user.

#### Scenario: A listed key
- **WHEN** a member with a listed key jumps through the gate to the gateway
- **THEN** the jump opens

#### Scenario: A password (hostile)
- **WHEN** a client offers a password for `labgate` or `root`
- **THEN** refused

### Requirement: The gate leads to the gateway only

A session through the gate SHALL carry direct TCP channels to the gateway's SSH port only, and SHALL open no shell, command, terminal, remote forward, agent or socket forward.

#### Scenario: Asking for a shell (hostile)
- **WHEN** a member with a listed key runs `ssh labgate@<gate>` or asks for a command
- **THEN** no shell or command runs on the host

#### Scenario: A proxy to elsewhere (hostile)
- **WHEN** a member asks the gate for a channel to `1.1.1.1:443`, `127.0.0.1:22` or the gateway's port 80
- **THEN** refused

#### Scenario: A remote forward (hostile)
- **WHEN** a member asks for `-R` on the gate
- **THEN** refused

### Requirement: Keys are added through a checked list

`seiaic-techlab gate ssh add <name> <public key>` SHALL accept one public key of an allowed type and a name `[a-z0-9][a-z0-9_.-]{0,62}`, SHALL write the restrictions itself, and SHALL refuse options carried in the input.

#### Scenario: A key with smuggled options (hostile)
- **WHEN** the input is `command="sh" ssh-ed25519 AAAA...` or carries `permitopen=`
- **THEN** refused, nothing written

#### Scenario: A weak key type (hostile)
- **WHEN** the input is an `ssh-rsa` or `ssh-dss` key
- **THEN** refused

#### Scenario: A removed key
- **WHEN** `gate ssh remove <name>` runs and the configuration is installed again
- **THEN** the next connection with that key is refused

### Requirement: The gates bind where they are told

`LAB_GATE_BIND` SHALL be the loopback or an address of a WireGuard interface of the host; any other address SHALL be refused before a configuration is written.

#### Scenario: Every address (hostile)
- **WHEN** `LAB_GATE_BIND` is `0.0.0.0`, `::` or the host's LAN address
- **THEN** refused
