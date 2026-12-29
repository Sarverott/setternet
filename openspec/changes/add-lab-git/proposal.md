# The lab's git server: Gitea at git.lab.internal

## Why

Phase 2 is done when `git.lab.internal` accepts pushes. Code written in the lab should be
kept in the lab first (the BOS rule: private work on a self-hosted server, public on GitHub),
reachable by HTTPS through the door and by SSH for pushes.

## What Changes

- Gitea (rootless image) in Podman on `lab-services`, SQLite, data in `/srv/lab/gitea`.
- HTTPS at `git.lab.internal` through the door; SSH for git on `10.88.0.20:2222`.
- Locked down from the start: install locked, no self-registration, sign-in required to view,
  offline mode (no avatars or assets from the internet), webhooks and migrations to the lab only.
- The admin created by `task lab:services` with a generated secret in `secrets/`; Gitea's own
  secrets (`SECRET_KEY`, `INTERNAL_TOKEN`) generated there too.

## Capabilities

### New Capabilities

- `lab-git`: A git server in the lab that only known users can read and push to, which
  never calls out of the lab on its own.

### Modified Capabilities

None.

## Out of scope

Gitea Actions and its runner (it needs a container engine of its own: a later change with
its own threats); mirrors to GitHub; backups (phase 4); LDAP or OAuth logins.

## Impact

`services/containers/quadlet/gitea.container`, `services/containers/gitea/app.ini` (template),
`scripts/lab-secrets.sh`, the services VM's nftables (2222 from the lab), `.env.example`,
tests and red-team samples, `docs/lab/git.md`, a glossary page.

Threats it stands against: a stranger registering, anonymous reading, the server fetching
from or posting to the internet or the lab's own internals (webhooks, migrations), secrets in
the repository, a git SSH port that opens a shell.
