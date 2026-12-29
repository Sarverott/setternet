# Lab API

## Purpose

The lab's state over HTTP for tools and agents: read-only, on the loopback, behind a token,
described by an exported OpenAPI document.

## Requirements

### Requirement: The API listens on the loopback only

`api serve` SHALL refuse to bind any address other than 127.0.0.1 or ::1.

#### Scenario: Asked to listen on all addresses (hostile)
- **WHEN** `api serve --host 0.0.0.0`
- **THEN** it refuses and starts nothing

### Requirement: Every endpoint but health needs the token

Requests without `Authorization: Bearer <token>` matching `secrets/api.token` SHALL get 401, compared in constant time.

#### Scenario: No token (hostile)
- **WHEN** GET /v1/settings without a token
- **THEN** 401, and no settings in the body

#### Scenario: A wrong token (hostile)
- **WHEN** a token that differs in its last character
- **THEN** 401

### Requirement: Answers carry no secrets

Settings SHALL be returned without any key whose name holds PASSWORD, TOKEN, SECRET or KEY.

#### Scenario: A secret in .env
- **WHEN** `.env` holds `LAB_SOMETHING_TOKEN=x`
- **THEN** GET /v1/settings does not show it

### Requirement: Requests from web pages are refused

A request whose Host header is not the loopback SHALL get 400; no CORS headers SHALL be sent.

#### Scenario: DNS rebinding (hostile)
- **WHEN** a request with `Host: evil.example`
- **THEN** 400

### Requirement: The OpenAPI document is exported

`docs/api/openapi.json` SHALL equal the document the code makes.

#### Scenario: Code changed, export forgotten
- **WHEN** an endpoint is added without exporting
- **THEN** the test fails
