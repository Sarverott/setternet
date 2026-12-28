# The lab's state over HTTP, described by OpenAPI

## Why

Tools and agents need the lab's state without parsing command output. An HTTP API with an OpenAPI document gives one described surface; it must not become a new door into the host.

## What Changes

- `seiaic-techlab api serve`: FastAPI on 127.0.0.1 (refused on any other address), a bearer token from `secrets/api.token` (made when missing, 32 random bytes).
- Read-only endpoints under `/v1`: health, settings (secrets left out), console mode, machines (libvirt's list).
- The OpenAPI document served only with the token and exported to `docs/api/openapi.json`; a test fails when the code and the export differ.
- No Swagger UI (it loads scripts from a CDN), no CORS, request bodies capped, security headers on every answer.

## Capabilities

### New Capabilities

- `lab-api`: The lab's state over HTTP on the loopback, with a token, described by OpenAPI.

### Modified Capabilities

None.

## Out of scope

Actions (start, stop, run) over HTTP: they come in a later change with their own threats; TLS (loopback only).

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
