# Tasks

## 1. The way

- [ ] 1.1 `.env.example`: `LAB_AI_HOST_OLLAMA=0`; with `1`, the gateway's rule and the upstream `host` of kind `ollama`
- [ ] 1.2 `task lab:ollama:check`

## 2. Verification

- [ ] 2.1 Red-team samples: with the setting `1`, lab-client and the bastion cannot reach 11434; the services VM cannot reach the host's port 22 or 8750; with `0` nothing reaches the host
- [ ] 2.2 On the lab: a chat through `ai.lab.internal` to `host/<model>`
- [ ] 2.3 `task check` passes
- [ ] 2.4 Docs: `docs/lab/ai-gateway.md`
