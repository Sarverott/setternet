# The web gate: the lab's API and UI from outside the host

## Why

Sett decided (Q11, changelog phase 4) that the lab is "solid compound controlled by
webservers api and with web ui to access it from outside (noVNC, xterm)", with SSH as the
second gate and no other open ports. This change makes the web gate itself: TLS, who may
come in, the session, the lab's API behind it, and a first UI. Terminals and desktops come
in the next two changes (`add-web-terminals`, `add-web-desktops`), each with its own threats.

## What Changes

- `seiaic-techlab gate serve`: the lab API (`api.py`) and the UI over HTTPS on `LAB_GATE_BIND`
  (default `127.0.0.1`), port `LAB_WEB_GATE_PORT` (default 8443).
- Who may come in, two factors: a device certificate from the lab's device CA (TLS client
  certificate, `seiaic-techlab gate device add <name>` makes a `.p12` for the device), then a
  TOTP code (RFC 6238) for the member. Without a listed certificate, the TLS handshake fails
  and no HTTP is spoken.
- A session cookie after login (`__Host-` prefix, `Secure`, `HttpOnly`, `SameSite=Strict`), 12 h
  at most, 30 min idle; a CSRF token on every request that changes state.
- The UI: Vue 3 single-file components with templates, **no JSX**, built by Vite into static
  files; laid out like shakespeare-gui (`<Part>/_index.vue`, `_controller.js`, `_setup.json`);
  first views from Laufeison's set: Machines and System. Strict Content-Security-Policy.
- The loopback API (`api serve`, bearer token) stays as it is for tools on the host.

## Capabilities

### New Capabilities

- `web-gate`: The lab's API and UI reachable from a member's device over HTTPS, only with a
  listed device certificate and the member's code.

### Modified Capabilities

None.

## Out of scope

Terminals (`add-web-terminals`) and desktops (`add-web-desktops`); actions that change the lab
(up, down, rebuild) through the gate; several members with roles (one member's codes for now);
the docs as an Astro site (nice to have, later); WebAuthn passkeys (a later step up from TOTP).

## Impact

`src/seiaic-techlab/seiaic_techlab/{gate,totp,api,cli}.py`, `src/techlab-ui/` (Vue, Vite),
`package.json` (the UI's dependencies), `scripts/lab-secrets.sh` (the device CA, the gate's
certificate, the TOTP seed), `.env.example`, tests and red-team samples (Python and the UI),
`docs/lab/gates.md`, `docs/code/web-gate.md`, glossary pages, AGENTS.md.

Threats it stands against: a stranger reaching any page, a stolen device without the code,
a stolen code without the device, guessing codes, a hostile page driving the member's
session (CSRF, clickjacking, DNS rebinding), scripts injected into the UI, a gate on every
network of the host, a supply-chain swap in the UI's packages.
