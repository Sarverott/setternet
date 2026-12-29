## ADDED Requirements

### Requirement: Lab hosts are verified with the lab CA

For a host ending in `.lab.internal`, the client SHALL verify the certificate against `secrets/lab-ca.crt` only; for other hosts, against the system's store.

#### Scenario: The lab's gateway
- **WHEN** `seiaic-techlab ai models` calls `https://ai.lab.internal/v1`
- **THEN** the door's certificate is accepted

#### Scenario: A certificate from elsewhere (hostile)
- **WHEN** `ai.lab.internal` presents a certificate signed by a public CA or self-signed
- **THEN** the call fails with a certificate error
