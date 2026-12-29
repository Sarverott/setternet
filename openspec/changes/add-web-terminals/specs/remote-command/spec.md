## ADDED Requirements

### Requirement: Interactive sessions keep the same checks

An interactive session with a terminal SHALL use the same lab key, pinned host keys and gateway jump as single commands, and SHALL close after its idle limit.

#### Scenario: A changed host key (hostile)
- **WHEN** a terminal is opened to a machine whose host key changed
- **THEN** refused before any data is exchanged
