# Tasks

## 1. Settings and secrets

- [ ] 1.1 `.env.example`: `LAB_AI_UPSTREAMS` and, per name, `LAB_AI_UPSTREAM_<NAME>` (kind and URL) and `LAB_AI_UPSTREAM_<NAME>_MODELS`; default `LAB_AI_BASE_URL=https://ai.lab.internal/v1`, `ai.lab.internal` in `LAB_AI_ALLOWED_HOSTS`; their checks
- [ ] 1.2 `task lab:secrets`: `secrets/ai.key` (the lab key) generated if absent; `secrets/ai-upstream/<name>.key` read, never generated

## 2. The gateway

- [ ] 2.1 `services/containers/litellm/config.yaml` template and its generator in `seiaic_techlab`: one route per allowed model of each upstream (`<name>/<model>`), the four kinds mapped to their providers, each route reading only its own key, telemetry off, no callbacks, no UI, client-side base URLs refused
- [ ] 2.2 `services/containers/quadlet/litellm.container`: pinned by digest, the upstream key as a Podman secret, read-only root
- [ ] 2.3 The door's route for `ai.lab.internal`: only `/v1/chat/completions`, `/v1/messages`, `/v1/models`; request fields that pick an upstream stripped; body cap
- [ ] 2.4 Stub upstreams (OpenAI- and Anthropic-compatible echo) for the lab test, until a real one is set

## 3. The client

- [ ] 3.1 `seiaic_techlab.ai`: the lab CA for `*.lab.internal`, the system store otherwise
- [ ] 3.2 `seiaic_techlab.ai`: the Anthropic API (`/v1/messages`) beside OpenAI's; `ai chat --api openai|anthropic`; the same caps, no redirects, control sequences stripped

## 4. Verification

- [ ] 4.1 Red-team samples: a request with `api_base` to `169.254.169.254`, a model not listed, no key, a wrong key, an upstream key appearing in the generated config or logs, a non-https upstream outside the lab, an upstream at `127.0.0.1` or `169.254.169.254`, an unknown kind, an upstream name with `/` or `..`, a model name with control characters, one upstream's key in another's route, LiteLLM's admin paths through the door, a certificate not from the lab CA for `ai.lab.internal`
- [ ] 4.2 On the lab: `seiaic-techlab ai models` lists the allowed models only; a chat answers through each stub by both APIs; with the tunnel down, the gateway answers an error and nothing leaves by the WAN
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/lab/ai-gateway.md`, `docs/code/ai-bridge.md`, a glossary page, AGENTS.md
