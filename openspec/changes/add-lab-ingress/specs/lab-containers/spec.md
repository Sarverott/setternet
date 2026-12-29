## ADDED Requirements

### Requirement: Service units obey the same refusals

Every Quadlet unit in `services/containers/quadlet/` SHALL pass the checks that `containers run` applies: images from allowed registries pinned by digest, all capabilities dropped, no new privileges, no host network or namespaces, no devices, volumes only below `/srv/lab/`, no container socket.

#### Scenario: A clean unit
- **WHEN** the unit for Traefik is checked
- **THEN** it passes

#### Scenario: A privileged unit (hostile)
- **WHEN** a unit sets `Privileged=true`, `Network=host`, `AddCapability=SYS_ADMIN` or `AddDevice=/dev/kvm`
- **THEN** the check fails naming the line

#### Scenario: A smuggled option (hostile)
- **WHEN** a unit's `PodmanArgs=` carries `--privileged` or `--security-opt=seccomp=unconfined`
- **THEN** the check fails

#### Scenario: An image without digest (hostile)
- **WHEN** a unit's image has a tag only
- **THEN** the check fails
