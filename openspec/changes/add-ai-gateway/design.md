# Design: the lab's AI gateway

## Context

The door (change `add-lab-ingress`) routes `ai.lab.internal` to a container on
`lab-services`. The upstream is reached through the gateway's tunnel; when the tunnel is
down, the upstream is unreachable and the gateway answers with an error, never by another way.

```mermaid
flowchart LR
    tools["lab tools<br/>OpenCode, seiaic-techlab ai, MCP clients"]
    door["Traefik<br/>ai.lab.internal"]
    llm["LiteLLM<br/>lab key in, each upstream's key out"]
    oa["OpenAI-compatible"]
    an["Anthropic-compatible"]
    ol["Ollama"]
    hf["Hugging Face endpoint"]
    tools ---|"lab key, TLS, OpenAI or Anthropic API"| door
    door --- llm
    llm ---|"through wg0"| oa
    llm ---|"through wg0"| an
    llm ---|"through wg0"| ol
    llm ---|"through wg0"| hf
```

## Decisions

### Upstreams are named, each with its kind, URL, key and models

Sett asked for four kinds (Q10). One upstream is two lines and a key file, stupid simple and readable:

```sh
LAB_AI_UPSTREAMS=corp,local
LAB_AI_UPSTREAM_CORP=anthropic https://ai.corp.example/
LAB_AI_UPSTREAM_CORP_MODELS=claude-sonnet-5-6,claude-haiku-5-5
LAB_AI_UPSTREAM_LOCAL=ollama http://10.88.0.30:11434
LAB_AI_UPSTREAM_LOCAL_MODELS=qwen3:8b
```

The key, if the kind needs one, is `secrets/ai-upstream/<name>.key` (0600). Kinds map to
LiteLLM's providers: `openai` to `openai/` with `api_base` (any OpenAI-compatible server,
LiteLLM and vLLM included), `anthropic` to `anthropic/` with `api_base`, `ollama` to
`ollama_chat/`, `huggingface` to `huggingface/` (an Inference Endpoint or TGI URL).
A model is published as `<name>/<model>` (`corp/claude-sonnet-5-6`), so two upstreams
cannot shadow each other's models and the client always sees which upstream answers.

Checks: the name `[a-z0-9]{1,20}`; the kind one of the four; the URL `https://` unless the
host is a lab address (`10.88.0.0/24`) or a name under `lab.internal`; never link-local,
metadata or loopback (the shared `guard.url` check); a model name without `/` or control
characters, at most 128 characters.

*Not taken:* one upstream with a free-form provider string. It would accept any of
LiteLLM's 100+ providers, each with its own way of reading keys and URLs; four kinds are
four things to check.

### Both APIs to the clients

LiteLLM answers OpenAI's `/v1/chat/completions` and Anthropic's `/v1/messages` and translates
between them, so a model from any kind answers through either API. The door routes only
these paths and `/v1/models`; every other path of LiteLLM (its admin routes, key management,
`/config`, health details) answers 404 at the door.

*Not taken:* exposing LiteLLM's whole path set and relying on its own auth for each route.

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

### The upstreams' keys stay on the services VM

Each `secrets/ai-upstream/<name>.key` goes to the VM as a Podman secret (`podman secret create`,
mounted as a file into LiteLLM only) and is referenced from its own route only, so a key is
sent to its own upstream and no other. No key is in the config file, the environment of other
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
| an upstream URL pointing inside (SSRF by settings) | `LAB_AI_UPSTREAM_<NAME>` | the shared URL check: no loopback, link-local or metadata; `https://` outside the lab |
| a key sent to the wrong upstream | routes | each route reads only its own upstream's secret; models named `<upstream>/<model>` |
| LiteLLM's admin routes reached | paths | the door routes only `/v1/chat/completions`, `/v1/messages`, `/v1/models` |
| a client reaches models the member did not allow | `model` | only the listed models exist in `model_list`; others answer 400 |
| an upstream key leaks | config, environment, logs, errors | Podman secrets mounted into LiteLLM only; never in config, logs or answers; clients hold a different key |
| a client without the key | HTTP | every route needs the lab key; the door adds nothing |
| the gateway phones home | telemetry, callbacks | off in the generated config; the tunnel is the only way out |
| a swapped image | the registry | pinned by digest; bumps reviewed |
| prompt or answer stored where it should not be | logs | log level ERROR, no message bodies |
| an upstream that answers with escape sequences or floods | answers | `seiaic-techlab ai` strips control sequences and caps answers (ai-bridge) |
| a man in the middle inside the lab | TLS | clients verify against the lab CA |

## Risks

- One shared lab key until the database arrives; rotation is the remedy, stated above.
- LiteLLM is a large program that changes fast. Its exposure is the lab network only.
- Until the corporate upstream is set in `.env`, the end-to-end test runs against stub
  upstreams on the services VM: one OpenAI-compatible and one Anthropic-compatible echo
  container. Ollama and Hugging Face are checked by the generated configuration only until
  one is reachable from the lab.
- Translation between the two APIs is LiteLLM's; features one side lacks (tools, images,
  thinking blocks) may be dropped or refused. The docs list what was tried.
