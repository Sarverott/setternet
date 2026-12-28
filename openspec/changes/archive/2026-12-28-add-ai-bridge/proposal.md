# An AI bridge to Ollama and LiteLLM

## Why

Draft 3 routes the lab's AI through LiteLLM to the company's models; Ollama runs local ones. The lab's tools need one small client for an OpenAI-compatible endpoint that cannot be turned against internal addresses.

## What Changes

- `seiaic-techlab ai models|chat` against `LAB_AI_BASE_URL` (default Ollama's `http://127.0.0.1:11434/v1`), key from `secrets/ai.key` when present.
- Hosts allowed by `LAB_AI_ALLOWED_HOSTS`; addresses resolved and checked: link-local and cloud metadata never; no redirects followed.
- Timeouts and a cap on the answer's size; the model's answer is data, never run.

## Capabilities

### New Capabilities

- `ai-bridge`: Chat with an OpenAI-compatible endpoint on allowed hosts only.

### Modified Capabilities

None.

## Out of scope

Running or pulling models, LiteLLM's own deployment (phase 2 services VM), agents.

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
