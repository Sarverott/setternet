## ADDED Requirements

### Requirement: Consoles reached from the bastion

In console mode `bastion`, every serial console SHALL listen on `10.77.0.1` only and SHALL ask for root's password; the host's loopback and other addresses SHALL have no console port.

#### Scenario: A console from the bastion
- **WHEN** `seiaic-techlab console gateway` runs on the bastion
- **THEN** the gateway's login prompt answers

#### Scenario: A console on another address (hostile)
- **WHEN** a console in mode `bastion` is set to listen on `127.0.0.1` or `0.0.0.0`
- **THEN** refused before OpenTofu runs
