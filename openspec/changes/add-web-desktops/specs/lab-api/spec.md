## ADDED Requirements

### Requirement: A machine's display port, read-only

`GET /v1/machines/<name>/display` SHALL answer a `lab-*` machine's VNC address and port as libvirt reports it, with the token, and SHALL refuse other names.

#### Scenario: A lab machine with a screen
- **WHEN** the bastion asks for the display of a lab machine with a screen
- **THEN** it gets `10.77.0.1` and the port

#### Scenario: Another domain (hostile)
- **WHEN** the name is not `lab-*`, or is `lab-x;id` or `../lab-gateway`
- **THEN** 404, and virsh is not called
