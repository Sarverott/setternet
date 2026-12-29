# Services VM

## Purpose

lab-services: a Debian machine behind the gateway, reachable only by the lab's key, running
rootless Podman, its image and host key checked before use (change add-services-vm, #83;
docs/lab/services-vm.md).

## Requirements

### Requirement: The base image is checked before use

The builder SHALL compute the SHA-512 of the downloaded Debian image and SHALL refuse to open it when the result differs from `LAB_DEBIAN_IMAGE_SHA512`.

#### Scenario: A matching image
- **WHEN** the downloaded image's SHA-512 equals the pinned one
- **THEN** the image is baked and written to `data/images/`

#### Scenario: A swapped image (hostile)
- **WHEN** one byte of the downloaded image differs
- **THEN** the build stops with an error naming both checksums, and no image is written

#### Scenario: An image from a plain-text URL (hostile)
- **WHEN** `LAB_DEBIAN_IMAGE` starts with `http://` or names a file outside `https://`
- **THEN** refused before anything is downloaded

#### Scenario: A malformed checksum (hostile)
- **WHEN** `LAB_DEBIAN_IMAGE_SHA512` is not 128 hexadecimal digits
- **THEN** refused before anything is downloaded

### Requirement: The machine sits behind the gateway only

`lab-services` SHALL have one network interface, on `virbr-lab`, at `LAB_SERVICES_IP` (default `10.88.0.20`), with `10.88.0.1` as its only gateway.

#### Scenario: The tunnel goes down
- **WHEN** the gateway's WireGuard tunnel is down
- **THEN** the machine reaches nothing outside `10.88.0.0/24` (`task lab:net-check` from the machine)

#### Scenario: An address outside the lab (hostile)
- **WHEN** `LAB_SERVICES_IP` is `192.168.1.5`, `10.88.0.1` or `10.88.0.50`
- **THEN** refused before OpenTofu runs

### Requirement: Only the lab's key opens the machine

sshd on `lab-services` SHALL accept the lab's key for the user `lab` only; password logins and root logins SHALL be refused, and SSH SHALL be accepted from the gateway's address only.

#### Scenario: A password login (hostile)
- **WHEN** a client offers a password for `lab` or `root`
- **THEN** refused

#### Scenario: SSH from another lab machine (hostile)
- **WHEN** lab-client opens a connection to port 22 of the machine
- **THEN** it is dropped

### Requirement: Containers run without root

Podman on `lab-services` SHALL run as the user `svc`, which SHALL NOT have sudo or membership in an administrative group.

#### Scenario: Podman reports its mode
- **WHEN** `podman info` runs as `svc`
- **THEN** it reports rootless

#### Scenario: The service user asks for root (hostile)
- **WHEN** `svc` runs `sudo -n true`
- **THEN** it fails
