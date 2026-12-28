## ADDED Requirements

### Requirement: Tools are read-only by default

Without `LAB_MCP_ALLOW_ACTIONS=1` the server SHALL list and run read-only tools only.

#### Scenario: Calling an action tool (hostile)
- **WHEN** an agent calls net_check while actions are not allowed
- **THEN** the tool is not listed and the call is refused

### Requirement: No secret leaves through a tool

Settings returned by a tool SHALL leave out keys holding PASSWORD, TOKEN, SECRET or KEY.

#### Scenario: Asking for the settings
- **WHEN** an agent calls settings
- **THEN** no secret value is in the result
