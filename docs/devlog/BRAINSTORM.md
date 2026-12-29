# BRAINSTORM: open questions

Questions for the owner, `## Q<n>. <title>`, each with a *Lean:* (what the
agent would pick). Answer in [ORDERS.md](ORDERS.md) (or in the chat).

Q1-Q7 were answered (changelog phase 1), Q9-Q11 too (changelog phase 4).

## Q8. What SEIAIC stands for

`src/seiaic-techlab/` holds the lab's control in Python (#32). The glossary page
`docs/glossary/seiaic-techlab.md` says what it does, but not what the name means.

*Lean:* write its expansion and its story (technomancy) into that glossary page.

## Q12. Where the gates listen

The SSH gate and the web gate (Q11) are the lab's only open ports. Changes `add-ssh-gate`
and `add-web-gate` let them bind one address, `LAB_GATE_BIND`, and refuse `0.0.0.0`.
Which address should it be: the host's WireGuard address that the Chromebook uses (Q2),
the host's LAN address, or both?

*Lean:* the host's WireGuard address only, `127.0.0.1` until that tunnel exists; never the
LAN, so the gates are invisible to everything that is not in the WireGuard network.

## Q13. How the web gate knows it is you

Change `add-web-gate` plans two factors: a device certificate (each device gets its own
`.p12`, revoked by removing one line) and a TOTP code from a phone app. No password.

*Lean:* that, with WebAuthn passkeys as the next step up once the gate works.

## Q14. An Ollama on the host for the lab

The host has the GPU; the lab has no way to the host by design (only the gateway, and
from it only the tunnel). Should the services VM reach an Ollama on the host (one
firewall rule on the gateway: `10.88.0.20` to the host's `virbr-wan` address, port 11434,
nothing else)?

*Lean:* yes, behind a setting off by default (`LAB_AI_HOST_OLLAMA=0`), as its own change
after `add-ai-gateway`.

## Q15. The minimal dev machine

Q11 says the services are reached "by minimalistic dev or full dev machine". The full one is
phase 3's Parrot OS VM. What is the minimal one?

*Lean:* a small Debian VM baked like the services VM (git, gh, OpenCode, Python with uv, Node;
no desktop), 2 GB RAM, reached by the SSH gate and the web gate's terminals; built early in
phase 3, before Parrot OS.
