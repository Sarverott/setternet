# Security

## Reporting

Report a vulnerability privately by e-mail to **sett@sarverott.com**, not in
a public issue. Write what you found, how to repeat it and what it exposes.

**The project is an early prototype, not secured for real use.** Its known weaknesses
(a root shell on the lab's serial consoles for anyone logged into the host, DNS outside
the tunnel unless configured, keys unencrypted on disk, and more) are listed in
[docs/lab/security.md](../docs/lab/security.md); there is no need to report those.

## What counts here

- **A leaked key or token**: setternet passport keys (`.BOS/setup/setternet/`),
  SSH or WireGuard keys, API tokens. They belong in `.env` or `secrets/`,
  which git ignores.
- **A way for one host to act as another**, or to get privileges in a zone it
  was not given.
