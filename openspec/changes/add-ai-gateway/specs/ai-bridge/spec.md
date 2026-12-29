## ADDED Requirements

### Requirement: Lab hosts are verified with the lab CA

For a host ending in `.lab.internal`, the client SHALL verify the certificate against `secrets/lab-ca.crt` only; for other hosts, against the system's store.

#### Scenario: The lab's gateway
- **WHEN** `seiaic-techlab ai models` calls `https://ai.lab.internal/v1`
- **THEN** the door's certificate is accepted

#### Scenario: A certificate from elsewhere (hostile)
- **WHEN** `ai.lab.internal` presents a certificate signed by a public CA or self-signed
- **THEN** the call fails with a certificate error

### Requirement: The Anthropic API is spoken too

`seiaic-techlab ai chat --api anthropic` SHALL call `/v1/messages` with the same checks as the OpenAI API: allowed hosts only, no redirects, answers capped, control sequences stripped.

#### Scenario: A chat by the Anthropic API
- **WHEN** `ai chat --api anthropic` runs against the gateway
- **THEN** the answer's text is printed

#### Scenario: A flood by the Anthropic API (hostile)
- **WHEN** the answer exceeds the cap
- **THEN** it is cut off with an error
