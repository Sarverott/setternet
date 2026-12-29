# lab-bastion

## Purpose

lab-bastion is the lab's entry (Q15): an Alpine machine on `virbr-lab` and `virbr-ctl`, the network only it and the host share. Every SSH to a lab machine passes through it, it files the lab's logs by sender address, it serves the lab's time, and its vault disk keeps the secrets the lab produces. Built in #86 (archived change `2026-12-29-add-bastion`); how it is made and what was checked: `docs/lab/bastion.md`.

## Requirements

### Requirement: Only the host and the bastion share the control network

`virbr-ctl` SHALL have two members, the host (`10.77.0.1`) and `lab-bastion` (`10.77.0.10`); what the bastion needs from the host SHALL listen on `10.77.0.1` only.

#### Scenario: Another machine on the control network (hostile)
- **WHEN** an OpenTofu file attaches any machine but the bastion to `virbr-ctl`
- **THEN** `task check` fails

### Requirement: Every SSH to a lab machine passes through the bastion

Lab machines SHALL accept SSH from the bastion's lab address only, once the bastion exists.

#### Scenario: SSH around the bastion (hostile)
- **WHEN** lab-client opens a connection to port 22 of lab-services
- **THEN** it is dropped

#### Scenario: Through the bastion
- **WHEN** `seiaic-techlab ssh run services -- id` runs from the host
- **THEN** it jumps through the bastion and succeeds

#### Scenario: One host identity
- **WHEN** a client asks the bastion's sshd for any host key type
- **THEN** only the ed25519 key pinned before its first boot is offered

### Requirement: Logs are collected by sender

The bastion SHALL accept logs over TCP from `10.88.0.0/24` only, SHALL file them by the sender's address, and SHALL cap line length, rate per sender and total size.

#### Scenario: A forged name (hostile)
- **WHEN** lab-client sends a line claiming to come from `lab-gateway`
- **THEN** it is filed under lab-client's address

#### Scenario: A flood (hostile)
- **WHEN** one sender sends lines of 1 MiB or thousands of lines a second
- **THEN** lines are cut at 8 KiB, the excess is dropped, and other senders' logs still arrive

#### Scenario: Logs delivered out
- **WHEN** `task lab:logs` runs on the host
- **THEN** every machine's logs are in `data/logs-cache/<machine>/`

#### Scenario: A hostile archive (hostile)
- **WHEN** the archive pulled from the bastion holds a path leaving `data/logs-cache/`, a link, a device, or an address outside `virbr-lab`
- **THEN** that member is skipped and nothing is written outside `data/logs-cache/`

### Requirement: The lab takes its time from the bastion

The bastion SHALL serve NTP to `10.88.0.0/24` only and every lab machine SHALL use it.

#### Scenario: A query from outside (hostile)
- **WHEN** a host outside `10.88.0.0/24` asks the bastion for the time
- **THEN** it gets no answer

### Requirement: Produced secrets live in the vault

Secrets produced at run time SHALL be kept on the bastion's vault disk, each file readable by root and its one reader only.

#### Scenario: The dev user reads the vault (hostile)
- **WHEN** the user `lab` reads a file in `/srv/vault` without sudo
- **THEN** permission is denied
