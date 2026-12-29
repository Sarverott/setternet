## ADDED Requirements

### Requirement: Only the configured upstream is called

The gateway SHALL send requests only to `LAB_AI_UPSTREAM_BASE_URL`; a request SHALL NOT be able to choose another base URL, key or provider.

#### Scenario: A normal request
- **WHEN** a client sends a chat for an allowed model with the lab key
- **THEN** the gateway calls the configured upstream with the upstream key and returns its answer

#### Scenario: A request naming its own upstream (hostile)
- **WHEN** the request body carries `api_base` set to `http://169.254.169.254/` or `base_url` set to another server
- **THEN** no connection is made to that address, and the request is refused or served by the configured upstream only

#### Scenario: A plain-text upstream (hostile)
- **WHEN** `LAB_AI_UPSTREAM_BASE_URL` starts with `http://` and is not a lab address
- **THEN** refused when the configuration is generated

### Requirement: Only allowed models exist

The gateway SHALL serve exactly the models in `LAB_AI_UPSTREAM_MODELS`.

#### Scenario: Listing models
- **WHEN** a client asks `/v1/models`
- **THEN** it gets the allowed models and no others

#### Scenario: A model not allowed (hostile)
- **WHEN** a client asks for a model not in the list
- **THEN** it gets an error and the upstream is not called

### Requirement: The lab key is required, the upstream key is never shown

Every route SHALL require the lab key. The upstream key SHALL NOT appear in the generated configuration, the environment of any other container, logs or answers.

#### Scenario: No key (hostile)
- **WHEN** a request has no `Authorization` header or a wrong key
- **THEN** it gets 401 and the upstream is not called

#### Scenario: Looking for the upstream key (hostile)
- **WHEN** the generated configuration, the container's logs and an error answer are searched for the upstream key
- **THEN** it is not found

### Requirement: The gateway does not phone home

The generated configuration SHALL turn off telemetry, callbacks and the admin UI, and SHALL NOT log prompts or answers.

#### Scenario: The configuration is checked
- **WHEN** the generated `config.yaml` is read
- **THEN** telemetry is off and no callback is configured
