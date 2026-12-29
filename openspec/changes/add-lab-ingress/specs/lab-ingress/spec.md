## ADDED Requirements

### Requirement: Only listed names resolve and route

The gateway SHALL resolve `<name>.lab.internal` to the services VM only for names in `LAB_SERVICES_NAMES`, and the door SHALL have a route only for those names. Each name SHALL match `[a-z0-9-]{1,30}`.

#### Scenario: A listed name
- **WHEN** a lab machine asks for `ai.lab.internal`
- **THEN** it gets `10.88.0.20`

#### Scenario: An unlisted name
- **WHEN** a lab machine asks for `aj.lab.internal`
- **THEN** the name does not resolve

#### Scenario: A wildcard or a dotted name (hostile)
- **WHEN** `LAB_SERVICES_NAMES` holds `*`, `a.b`, `..` or `-x`
- **THEN** refused before anything is written to the gateway or the door

### Requirement: The lab CA signs for lab.internal only

The lab CA SHALL carry critical name constraints permitting `lab.internal` only, and its private key SHALL stay in `secrets/` on the host (0600).

#### Scenario: A leaf for a lab name
- **WHEN** a client trusting `secrets/lab-ca.crt` connects to `https://ai.lab.internal`
- **THEN** the certificate is accepted

#### Scenario: A leaf for another domain (hostile)
- **WHEN** a certificate for `example.com` signed by the lab CA is presented
- **THEN** the client rejects it

### Requirement: The door speaks TLS and nothing else carries requests

Port 443 SHALL serve the listed names with the lab's leaf and HSTS; port 80 SHALL answer every request with a redirect to `https://` and SHALL NOT pass it to a service.

#### Scenario: Plain HTTP
- **WHEN** a client asks `http://ai.lab.internal/v1/models`
- **THEN** it gets a redirect to `https://ai.lab.internal/v1/models` and no service sees the request

#### Scenario: An oversized request (hostile)
- **WHEN** a request body exceeds the route's cap
- **THEN** the door answers 413 and the service does not see it

### Requirement: The door cannot reach the container socket

The router SHALL take its routes from a file only; no container socket SHALL be mounted into it.

#### Scenario: A unit mounting the socket (hostile)
- **WHEN** a service unit mounts `podman.sock` or `docker.sock`
- **THEN** the unit check fails
