## ADDED Requirements

### Requirement: The API listens on the loopback, or on the control network for the bastion

`api serve` SHALL listen on `127.0.0.1` or `::1`, or on `10.77.0.1` (the host's address on `virbr-ctl`, shared with the bastion only); every other address SHALL be refused. The token SHALL be required on every endpoint but health, on every address.

#### Scenario: Serving the bastion
- **WHEN** `api serve --host 10.77.0.1` runs
- **THEN** the bastion reaches the API with the token

#### Scenario: Another address (hostile)
- **WHEN** `api serve` is asked for `0.0.0.0`, `10.88.0.1` or the host's LAN address
- **THEN** refused before a socket opens
