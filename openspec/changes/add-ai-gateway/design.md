# Design: the lab's AI gateway

## Context

The door (change `add-lab-ingress`) routes `ai.lab.internal` to a container on
`lab-services`. The upstream is reached through the gateway's tunnel; when the tunnel is
down, the upstream is unreachable and the gateway answers with an error, never by another way.

```mermaid
flowchart LR
    tools["lab tools<br/>OpenCode, seiaic-techlab ai, MCP clients"]
    door["Traefik<br/>ai.lab.internal"]
    llm["LiteLLM<br/>lab key in, upstream key out"]
    up["corporate AI<br/>through wg0"]
    tools ---|"lab key, TLS"| door
    door --- llm
    llm ---|"upstream key, allowed models only"| up
```

## Decisions

### Configuration is generated, and the client cannot change the upstream

`seiaic-techlab` writes LiteLLM's `config.yaml` from settings: one `model_list` entry per
allowed model, each with the fixed `api_base`. Clients send a model name; LiteLLM maps it.
Request fields that would pick another base URL, key or provider (`api_base`, `base_url`,
`api_key`, `custom_llm_provider`) are refused by LiteLLM's settings where it offers them,
and stripped by a Traefik middleware where it does not, so the check does not rest on one
program's defaults. The template's test asserts every setting is present.

*Not taken:* a wildcard model route (`*` to the upstream), which would let any client reach
any model the upstream key can reach, paid ones included.

### No database in phase 2

LiteLLM runs without Postgres: one lab key (the master key) for every client. The admin
UI, spend logs and virtual keys are off because they need the database.

*Not taken:* Postgres now. It is another container, another secret and another thing to
back up before anything needs it. The cost is stated: every lab client holds the same key,
so revoking one client means rotating the key for all (`task lab:secrets -- rotate ai`).

### The upstream key stays on the services VM

`secrets/ai-upstream.key` goes to the VM as a Podman secret (`podman secret create`, mounted
as a file into LiteLLM only). It is never in the config file, the environment of other
containers, logs or the API's answers. Clients get `secrets/ai.key`, a different key.

*Not taken:* the upstream key in `.env` or in `config.yaml`, which end up in backups,
process listings and error pages.

### Silent by default

`telemetry: false`, no success or failure callbacks, `LITELLM_LOG=ERROR`, no prompt or
answer in logs. The container's only way out is the gateway's tunnel, so a forgotten
callback to a public service would fail anyway, but it should not even be tried.

### The image is pinned and reviewed

The Quadlet unit pins `ghcr.io/berriai/litellm` by digest. A bump is a commit that names
the new version and links its release notes; the unit check refuses a tag without digest.

### The client trusts the lab CA for lab hosts

`seiaic-techlab ai` uses `secrets/lab-ca.crt` as `verify` when the host ends in
`.lab.internal`, and the system store otherwise. `ai.lab.internal` joins
`LAB_AI_ALLOWED_HOSTS` by default. A redirect is still an error; answers are still capped.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a request that points the gateway at another server (SSRF) | request fields `api_base`, `base_url` | refused by LiteLLM's settings and stripped at the door; only configured routes exist |
| a client reaches models the member did not allow | `model` | only the listed models exist in `model_list`; others answer 400 |
| the upstream key leaks | config, environment, logs, errors | Podman secret mounted into LiteLLM only; never in config, logs or answers; clients hold a different key |
| a client without the key | HTTP | every route needs the lab key; the door adds nothing |
| the gateway phones home | telemetry, callbacks | off in the generated config; the tunnel is the only way out |
| a swapped image | the registry | pinned by digest; bumps reviewed |
| prompt or answer stored where it should not be | logs | log level ERROR, no message bodies |
| an upstream that answers with escape sequences or floods | answers | `seiaic-techlab ai` strips control sequences and caps answers (ai-bridge) |
| a man in the middle inside the lab | TLS | clients verify against the lab CA |

## Risks

- One shared lab key until the database arrives; rotation is the remedy, stated above.
- LiteLLM is a large program that changes fast. Its exposure is the lab network only.
- Until the corporate upstream is known (BRAINSTORM Q10), the end-to-end test runs against
  a stub upstream: an OpenAI-compatible echo container on the services VM.
