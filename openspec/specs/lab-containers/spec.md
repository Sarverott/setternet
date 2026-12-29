# Lab containers

## Purpose

Containers started and stopped through Podman with checked names, images, ports and mounts,
hardened by default, and no option that lets a container own its host.

## Requirements

### Requirement: Container names are checked

A name SHALL match `[a-z0-9][a-z0-9_.-]{0,62}`; anything else SHALL be refused before podman runs.

#### Scenario: A name that is an option (hostile)
- **WHEN** the name is `--privileged`
- **THEN** refused, podman is not called

### Requirement: Images come from allowed registries

An image SHALL name a registry from `LAB_CONTAINER_REGISTRIES` and a tag or digest.

#### Scenario: An image without a registry (hostile)
- **WHEN** `evil/miner:latest`
- **THEN** refused

### Requirement: No container owns the host

Privileged mode, host network, PID or IPC namespaces, added capabilities and devices SHALL be refused.

#### Scenario: Asking for privileged (hostile)
- **WHEN** run with privileged set
- **THEN** refused

### Requirement: Mounts stay in the data directory

A volume's host side SHALL resolve below the allowed data directory.

#### Scenario: Escaping by .. (hostile)
- **WHEN** the host side is `data/../../etc`
- **THEN** refused
