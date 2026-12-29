# Tasks

## 1. Settings and secrets

- [ ] 1.1 `.env.example`: `LAB_AI_UPSTREAM_BASE_URL`, `LAB_AI_UPSTREAM_MODELS`; default `LAB_AI_BASE_URL=https://ai.lab.internal/v1`, `ai.lab.internal` in `LAB_AI_ALLOWED_HOSTS`; their checks
- [ ] 1.2 `task lab:secrets`: `secrets/ai.key` (the lab key) generated if absent; `secrets/ai-upstream.key` read, never generated

## 2. The gateway

- [ ] 2.1 `services/containers/litellm/config.yaml` template and its generator in `seiaic_techlab`: one route per allowed model, telemetry off, no callbacks, no UI, client-side base URLs refused
- [ ] 2.2 `services/containers/quadlet/litellm.container`: pinned by digest, the upstream key as a Podman secret, read-only root
- [ ] 2.3 The door's middleware for `ai.lab.internal`: request fields that pick an upstream stripped; body cap
- [ ] 2.4 A stub upstream (OpenAI-compatible echo) for the lab test, until the real one is known

## 3. The client

- [ ] 3.1 `seiaic_techlab.ai`: the lab CA for `*.lab.internal`, the system store otherwise

## 4. Verification

- [ ] 4.1 Red-team samples: a request with `api_base` to `169.254.169.254`, a model not listed, no key, a wrong key, an upstream key appearing in the generated config or logs, a non-https upstream, a certificate not from the lab CA for `ai.lab.internal`
- [ ] 4.2 On the lab: `seiaic-techlab ai models` lists the allowed models only; a chat answers through the stub; with the tunnel down, the gateway answers an error and nothing leaves by the WAN
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/lab/ai-gateway.md`, `docs/code/ai-bridge.md`, a glossary page, AGENTS.md
