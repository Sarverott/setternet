# AI bridge

## Purpose

Chat with an OpenAI-compatible endpoint (Ollama, LiteLLM) on allowed hosts only, never
following redirects, with bounded answers printed as plain text.

## Requirements

### Requirement: Only allowed hosts are called

A request SHALL go only to a host in `LAB_AI_ALLOWED_HOSTS`, and never to a link-local or metadata address, whatever the name resolves to.

#### Scenario: Metadata address (hostile)
- **WHEN** the base URL is `http://169.254.169.254/v1`
- **THEN** refused, nothing is sent

#### Scenario: A name resolving to link-local (hostile)
- **WHEN** an allowed-looking name resolves to 169.254.0.1
- **THEN** refused

### Requirement: Redirects are not followed

An answer that redirects SHALL be an error.

#### Scenario: Redirect to an internal host (hostile)
- **WHEN** the endpoint answers 302 to another host
- **THEN** the call fails and does not follow

### Requirement: Answers are bounded

An answer larger than the cap (default 4 MiB) SHALL be cut off with an error.

#### Scenario: A flood (hostile)
- **WHEN** the endpoint streams without end
- **THEN** the call stops at the cap
