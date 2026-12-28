# The AI bridge

`seiaic-techlab ai` talks to an OpenAI-compatible endpoint: Ollama on the host now, LiteLLM
on the services VM later (draft 3: one AI endpoint for the lab, to the company's models).

```sh
ollama serve &                                   # or LAB_AI_BASE_URL pointing at LiteLLM
uv run seiaic-techlab ai models
uv run seiaic-techlab ai chat --model llama3.2 "what is a kill-switch?"
echo "a long prompt" | uv run seiaic-techlab ai chat --model llama3.2
```

| Setting | Default | What |
| ------- | ------- | ---- |
| `LAB_AI_BASE_URL` | `http://127.0.0.1:11434/v1` | the endpoint |
| `LAB_AI_ALLOWED_HOSTS` | `127.0.0.1,localhost,*.lab.internal` | the only hosts it may call |
| `LAB_AI_MODEL` | empty | the model when `--model` is not given |
| `secrets/ai.key` | none | the endpoint's key (LiteLLM's virtual key), sent only to an allowed host |

## Its defences

| Threat | What stops it |
| ------ | ------------- |
| SSRF: cloud metadata, `file://`, internal services | allowed hosts only; the host's addresses resolved and checked (never link-local or metadata) |
| a redirect to somewhere else | redirects are an error, never followed |
| a proxy set in the environment | ignored (`trust_env=False`) |
| the key sent to a wrong host | sent only after the URL passed the checks |
| a huge answer | an error above 4 MiB |
| terminal escape sequences in a model's answer (clipboard writes, screen clearing) | taken out before printing |

**Residual risk**, said plainly: the HTTP client resolves the host's name again, so a DNS
server that answers differently the second time (rebinding) is not stopped by the check.
The allowed hosts are the loopback and the lab's own names, whose DNS is the lab's gateway.

Tried on this host: `ai models` against a fresh Ollama (it answers `"data": null` with no
model, now handled), and a chat with a missing model returning a clean error. Not tried: a
real chat answer (no model was downloaded) and LiteLLM (phase 2).
