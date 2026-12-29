## ADDED Requirements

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
