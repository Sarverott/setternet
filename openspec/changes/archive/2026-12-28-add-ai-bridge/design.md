# Design: an ai bridge to ollama and litellm

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| SSRF to cloud metadata or internal services | base URL | allowed hosts; resolved addresses checked; redirects off |
| the key sent to a wrong host | base URL | the key goes only to allowed hosts over the configured URL |
| a huge answer | the endpoint | answer size capped |
| prompt injection in the answer | the model | answers are printed as text, never executed |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
