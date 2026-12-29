## ADDED Requirements

### Requirement: The host's Ollama only when turned on, through one rule

With `LAB_AI_HOST_OLLAMA=1`, the services VM SHALL reach the host's `virbr-wan` address on TCP 11434 and nothing else of the host; other lab machines SHALL NOT reach it. With `0`, no lab machine SHALL reach the host.

#### Scenario: Turned on
- **WHEN** the setting is `1` and the AI gateway asks for `host/<model>`
- **THEN** the host's Ollama answers

#### Scenario: Another port of the host (hostile)
- **WHEN** the services VM connects to the host's port 22 or 8750
- **THEN** it is dropped

#### Scenario: Another lab machine (hostile)
- **WHEN** lab-client connects to the host's port 11434
- **THEN** it is dropped
