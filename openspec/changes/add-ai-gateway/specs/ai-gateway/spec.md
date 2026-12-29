## ADDED Requirements

### Requirement: Only the configured upstreams are called

The gateway SHALL send each request only to the upstream its model belongs to, with that upstream's key only; a request SHALL NOT be able to choose another base URL, key or provider. An upstream SHALL be of one of four kinds: `openai`, `anthropic`, `ollama`, `huggingface`.

#### Scenario: A normal request
- **WHEN** a client sends a chat for `corp/<model>`, an allowed model of the upstream `corp`, with the lab key
- **THEN** the gateway calls the upstream `corp` with its key and returns its answer

#### Scenario: An unknown kind (hostile)
- **WHEN** an upstream's kind is `bedrock`, empty or `openai;rm`
- **THEN** refused when the configuration is generated

#### Scenario: An upstream pointing inside (hostile)
- **WHEN** an upstream's URL is `http://127.0.0.1:4000`, `http://169.254.169.254/` or a name resolving to link-local
- **THEN** refused when the configuration is generated

#### Scenario: A request naming its own upstream (hostile)
- **WHEN** the request body carries `api_base` set to `http://169.254.169.254/` or `base_url` set to another server
- **THEN** no connection is made to that address, and the request is refused or served by the configured upstream only

#### Scenario: A plain-text upstream (hostile)
- **WHEN** an upstream's URL starts with `http://` and is not a lab address
- **THEN** refused when the configuration is generated

### Requirement: Clients speak either API

The gateway SHALL answer OpenAI's `/v1/chat/completions` and `/v1/models` and Anthropic's `/v1/messages` for every allowed model, and SHALL answer no other path through the door.

#### Scenario: The Anthropic API to an OpenAI-compatible upstream
- **WHEN** a client posts to `/v1/messages` for a model of an `openai` upstream
- **THEN** it gets an answer in Anthropic's format

#### Scenario: LiteLLM's admin paths (hostile)
- **WHEN** a client asks `/key/generate`, `/config/update`, `/ui` or `/health/readiness` at `ai.lab.internal`
- **THEN** it gets 404 from the door

### Requirement: Only allowed models exist

The gateway SHALL serve exactly the models listed for each upstream, each published as `<upstream>/<model>`.

#### Scenario: Listing models
- **WHEN** a client asks `/v1/models`
- **THEN** it gets the allowed models and no others

#### Scenario: A model not allowed (hostile)
- **WHEN** a client asks for a model not in the list
- **THEN** it gets an error and the upstream is not called

### Requirement: The lab key is required, the upstream key is never shown

Every route SHALL require the lab key. No upstream's key SHALL appear in the generated configuration, the environment of any other container, logs or answers.

#### Scenario: No key (hostile)
- **WHEN** a request has no `Authorization` header or a wrong key
- **THEN** it gets 401 and the upstream is not called

#### Scenario: Looking for the upstream key (hostile)
- **WHEN** the generated configuration, the container's logs and an error answer are searched for every upstream's key
- **THEN** it is not found

### Requirement: The gateway does not phone home

The generated configuration SHALL turn off telemetry, callbacks and the admin UI, and SHALL NOT log prompts or answers.

#### Scenario: The configuration is checked
- **WHEN** the generated `config.yaml` is read
- **THEN** telemetry is off and no callback is configured
