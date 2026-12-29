# Console access

## Purpose

The serial consoles of the lab's machines are reachable for debugging, but never by any
process of the host that merely can open a TCP port.

## Requirements

### Requirement: The console's mode is chosen by LAB_CONSOLE_MODE

The lab SHALL protect each machine's serial console by `LAB_CONSOLE_MODE`: `ssh` (the
default) or `password`. Any other value SHALL be refused before anything is built.

#### Scenario: An unknown mode
- **WHEN** `LAB_CONSOLE_MODE=open`
- **THEN** `seiaic-techlab console mode` fails and names the allowed modes

### Requirement: ssh mode has no TCP listener

In `ssh` mode the console SHALL be a pty that only libvirt opens (`virsh console`, or
`qemu+ssh://` from another machine with a key pair). No TCP port SHALL be open for it.

#### Scenario: Looking for the console's port
- **WHEN** the lab runs in ssh mode
- **THEN** nothing listens on 127.0.0.1:4501 or :4502, and `virsh console lab-gateway` gives a shell

### Requirement: password mode asks for a generated root password

In `password` mode the console SHALL listen on 127.0.0.1 only and SHALL ask for root's
password. The password SHALL be generated with at least 32 printable keyboard characters,
with lowercase, uppercase, digits and symbols, kept in `secrets/console-root.password`
(0600); only its SHA-512 crypt hash SHALL go into the image.

#### Scenario: A wrong password on the console
- **WHEN** someone on the host connects to 127.0.0.1:4501 and types a wrong password
- **THEN** the login is refused and no shell is given

### Requirement: SSH stays key-only

In both modes the machines' SSH servers SHALL refuse password logins.

#### Scenario: A password login over SSH
- **WHEN** a client offers only a password to the gateway's SSH
- **THEN** the login is refused (publickey only)

### Requirement: Consoles reached from the bastion

In console mode `bastion`, every serial console SHALL listen on `10.77.0.1` only and SHALL ask for root's password; the host's loopback and other addresses SHALL have no console port, and the host SHALL answer for `10.77.0.1` on `virbr-ctl` only (`task setup:firewall`).

#### Scenario: A console from the bastion
- **WHEN** `lab-console gateway` runs on the bastion
- **THEN** the gateway's login prompt answers

#### Scenario: The console port from another network (hostile)
- **WHEN** lab-gateway connects to `10.77.0.1:4501` over `virbr-wan`, with the host's rules installed
- **THEN** it is dropped

#### Scenario: A console on another address (hostile)
- **WHEN** a console in mode `bastion` is set to listen on `127.0.0.1` or `0.0.0.0`
- **THEN** refused before OpenTofu runs
