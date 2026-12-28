# Security

## Reporting

Report a vulnerability privately by e-mail to **sett@sarverott.com**, not in
a public issue. Write what you found, how to repeat it and what it exposes.

There are no released versions yet.

## What counts here

- **A leaked key or token**: setternet passport keys (`.BOS/setup/setternet/`),
  SSH or WireGuard keys, API tokens. They belong in `.env` or `secrets/`,
  which git ignores.
- **A way for one host to act as another**, or to get privileges in a zone it
  was not given.
