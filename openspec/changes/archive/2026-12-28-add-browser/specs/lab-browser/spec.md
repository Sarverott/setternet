## ADDED Requirements

### Requirement: Only the lab's pages are opened

A URL SHALL be http or https to localhost, 127.0.0.1 or a host under `.lab.internal`.

#### Scenario: A local file (hostile)
- **WHEN** the URL is `file:///etc/shadow`
- **THEN** refused, the browser is not started

#### Scenario: Another site (hostile)
- **WHEN** the URL is `https://example.com`
- **THEN** refused
