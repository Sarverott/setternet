# Design: the lab's git server

## Context

The door (change `add-lab-ingress`) routes `git.lab.internal` to a container on
`lab-services`. Git over SSH cannot be routed by name, so it gets its own port.

```mermaid
flowchart LR
    dev["lab machines<br/>dev machines, the gates' sessions"]
    door["Traefik<br/>git.lab.internal :443"]
    gitea["Gitea<br/>SQLite, /srv/lab/gitea"]
    dev ---|"HTTPS"| door
    door --- gitea
    dev ---|"SSH :2222, git only"| gitea
```

## Decisions

### Gitea, rootless image, SQLite

`docker.gitea.com/gitea:<version>-rootless`, pinned by digest, as `svc`. SQLite in the data
volume: one file, nothing to run beside it, enough for one owner and a few agents.

*Not taken:* Postgres (another container before it is needed). *Not taken:* Forgejo: the
roadmap names Gitea, and Gitea's MIT licence fits the rule of no licence friction; the
choice is open if Sett prefers it later.

### Locked before the first request

`app.ini` is generated with `INSTALL_LOCK=true`, `DISABLE_REGISTRATION=true`,
`REQUIRE_SIGNIN_VIEW=true`, `OFFLINE_MODE=true`, `DISABLE_GRAVATAR=true`,
`[webhook] ALLOWED_HOST_LIST=` the lab's names only, `[migrations] ALLOW_LOCALNETWORKS=false`
with no allowed domains, `[security] MIN_PASSWORD_LENGTH=32`, `[server] ROOT_URL=https://git.lab.internal/`.
The web installer never appears, so nobody can claim the server between start and setup.

*Not taken:* running the installer once by hand. Between the container's start and the
installer's end, whoever reaches the page first becomes the admin.

### Secrets made on the host

`task lab:secrets` makes Gitea's `SECRET_KEY`, `INTERNAL_TOKEN` and the admin's login secret
in `secrets/` (0600, names under `secrets/gitea/`). They reach the VM as Podman secrets and are
written into `app.ini` by Gitea's environment-to-ini mechanism, so the template in the repo
holds no secret. The admin is made by `gitea admin user create` from `task lab:services`.

### SSH for git on its own port, no shell

Gitea's built-in SSH server on `10.88.0.20:2222`; it serves git commands only and has no
shell. The VM's nftables allow 2222 from `10.88.0.0/24`.

*Not taken:* sharing the machine's sshd on 22 (an `AuthorizedKeysCommand` passthrough). It
mixes the lab's admin access with git users on one daemon.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a stranger claims the admin at first start | the web installer | `INSTALL_LOCK=true`; the admin made from the host |
| a stranger registers | sign-up page | `DISABLE_REGISTRATION=true` |
| anonymous reading of code | HTTP | `REQUIRE_SIGNIN_VIEW=true` |
| the server fetches internals (SSRF) | migrations, webhooks | `ALLOW_LOCALNETWORKS=false`, no allowed migration domains, webhooks to listed lab names only |
| the server calls the internet | avatars, assets | `OFFLINE_MODE=true`, `DISABLE_GRAVATAR=true`; the tunnel is the only way out anyway |
| a shell through git SSH | port 2222 | Gitea's built-in SSH serves git only |
| secrets in the repository | `app.ini` | the template carries none; Podman secrets fill them on the VM |
| password guessing on the web | login | 32-character minimum; the door's rate limit on `/user/login` |
| a swapped image | the registry | pinned by digest |

## Risks

- Gitea's built-in SSH server is its own code, not OpenSSH; it is reachable from the lab
  network only.
- SQLite does not like two writers; Gitea is the only one.
