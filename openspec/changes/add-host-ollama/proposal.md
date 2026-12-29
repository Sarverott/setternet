# The host's Ollama for the lab's AI gateway

## Why

The host has the GPU; the lab has no way to the host by design. Sett agreed (Q14,
changelog phase 4) to one narrow way: the services VM may reach an Ollama on the host,
off by default.

## What Changes

- `LAB_AI_HOST_OLLAMA=0` (default) or `1`. With `1`, the gateway forwards from `10.88.0.20`
  to the host's `virbr-wan` address, TCP 11434, and nothing else; the AI gateway gets an
  upstream of kind `ollama` named `host`.
- `task lab:ollama:check`: whether Ollama on the host listens on the `virbr-wan` address
  only (not on every address).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ai-gateway`: an upstream on the host, through one rule, when the member turns it on.

## Out of scope

Installing or configuring Ollama on the host (the member's); other services of the host.

## Impact

The gateway's firewall (`uci-defaults.sh`), the AI gateway's upstream list, `.env.example`,
tests and red-team samples, `docs/lab/ai-gateway.md`.

Threats it stands against: the lab reaching other services of the host, other lab machines
reaching the host, a kill-switch bypass through the host.
