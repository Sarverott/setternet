# Tasks

## 1. Settings and secrets

- [ ] 1.1 `task lab:secrets`: `secrets/gitea/` with `SECRET_KEY`, `INTERNAL_TOKEN` and the admin's login secret (0600), generated if absent
- [ ] 1.2 `.env.example`: `LAB_GIT_ADMIN` (the admin's name); its check

## 2. The server

- [ ] 2.1 `services/containers/gitea/app.ini` template: locked, offline, sign-in to view, webhooks and migrations to the lab only, no secrets
- [ ] 2.2 `services/containers/quadlet/gitea.container`: rootless image pinned by digest, Podman secrets, data in `/srv/lab/gitea`, 2222 on `10.88.0.20`
- [ ] 2.3 The VM's nftables: 2222 from `10.88.0.0/24`; the door's route for `git.lab.internal` with a rate limit on login
- [ ] 2.4 `task lab:services`: the admin created with `gitea admin user create`

## 3. Verification

- [ ] 3.1 Red-team samples: the sign-up page, an anonymous clone, a migration from `http://10.88.0.1/` and `http://169.254.169.254/`, a webhook to an outside host, a shell request on 2222, the template searched for secrets
- [ ] 3.2 On the lab: the admin creates a repository; a push over SSH (2222) and a clone over HTTPS (lab CA) from the services VM work; from a dev machine once phase 3 brings one
- [ ] 3.3 `task check` passes
- [ ] 3.4 Docs: `docs/lab/git.md`, a glossary page, AGENTS.md
