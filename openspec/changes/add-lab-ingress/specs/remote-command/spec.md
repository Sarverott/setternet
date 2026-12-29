## ADDED Requirements

### Requirement: Forwards listen on the host's loopback only

`seiaic-techlab ssh forward <machine> <port>` SHALL listen on `127.0.0.1` of the host, on a local port of 1024 or above, and SHALL carry the connection through the same pinned, key-only SSH session as remote commands.

#### Scenario: A forward to the door
- **WHEN** `ssh forward services 443 --local 8443` runs
- **THEN** `127.0.0.1:8443` reaches port 443 of the services VM

#### Scenario: Listening on every address (hostile)
- **WHEN** the listener is asked for `0.0.0.0`, `::` or the host's LAN address
- **THEN** refused before any socket opens

#### Scenario: A privileged local port (hostile)
- **WHEN** the local port is below 1024
- **THEN** refused
