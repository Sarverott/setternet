# Design: the web gate

## Context

The lab's control is `seiaic-techlab` on the host. Its API (`api serve`) answers on the
loopback with a bearer token, for tools. The web gate puts the same API and a UI in front of
a member's device (the Chromebook over WireGuard, Q2), on the address `LAB_GATE_BIND`
shared with the SSH gate (change `add-ssh-gate`).

```mermaid
flowchart LR
    device["member's device<br/>browser, device certificate"]
    gate["web gate on the host<br/>LAB_GATE_BIND:8443"]
    api["lab API<br/>machines, settings, console mode"]
    ui["UI<br/>Vue, static files"]
    lab["the lab<br/>through libvirt and SSH"]
    device ---|"TLS with client certificate, then TOTP"| gate
    gate --- api
    gate --- ui
    api --- lab
```

## Decisions

### Two factors: the device and the member

1. **The device:** TLS requires a client certificate signed by the lab's device CA
   (`secrets/gate/device-ca.{key,crt}`, separate from the lab CA, ECDSA P-256). Its
   fingerprint must also be listed in `secrets/gate/devices` (one line per device, name and
   SHA-256); removing the line revokes the device at the next handshake. A device without
   a listed certificate never reaches HTTP: no page, no error page, no version.
2. **The member:** a 6-digit TOTP code (RFC 6238, SHA-1, 30 s, one step of drift), its seed
   in `secrets/gate/totp` (0600), shown once as a QR code in the terminal by
   `seiaic-techlab gate totp init`. A code is accepted once (replay refused), five wrong codes
   lock the login for 15 minutes per device.

*Not taken:* a password. It is the factor most often reused and phished, and it would
need hashing, a reset path and a policy. *Not taken now:* WebAuthn passkeys, the strongest
second factor; they need more code on both sides, and the device certificate already ties
the session to hardware the member holds. They are the next step. *Not taken:* the
bearer token in the browser, which would sit in local storage where any injected script
reads it.

### The session lives in a cookie the page cannot read

After the code, the gate sets `__Host-techlab` (random 256 bits, `Secure`, `HttpOnly`,
`SameSite=Strict`, `Path=/`), kept server-side with the device's fingerprint: a cookie
presented with another device's certificate is refused. 12 h at most, 30 min idle. Every
request that changes state carries `X-CSRF-Token` matching the session's, and its `Origin`
must be the gate's own.

### The gate's certificate

`gate.lab.internal`, signed by the lab CA (change `add-lab-ingress`; its name constraint
`lab.internal` allows it). The device imports the lab CA once; the member points the name
at `LAB_GATE_BIND` (the WireGuard DNS or a hosts entry). The `Host` header must be that
name, or 421.

### The UI: Vue templates, no JSX, nothing from elsewhere

`src/techlab-ui/` holds Vue 3 single-file components with `<template>` and
`<script setup>` (JavaScript, no JSX, no TSX; a test refuses `.jsx`/`.tsx` files and JSX
plugins). Components follow shakespeare-gui's layout: `<Part>/_index.vue` (the view),
`_controller.js` (its logic), `_setup.json` (its settings). Views first taken from Laufeison's
set: **Machines** (the lab's machines and their state) and **System** (versions, console
mode, settings without secrets); Terminal and Desktop come with their changes.

Vite builds the UI with templates compiled ahead of time, so the runtime needs no `eval`.
The gate serves the built files from `data/ui/` (built by `task ui:build`, gitignored).
Every file comes from the gate: no CDN, no web fonts from outside.

Laufeison is the reference, not the code: its local shell bridge, its file routes that read
and write any path, and its terminals with passwords in YAML are not taken.

### A strict policy for the page

`Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self';
img-src 'self' data:; connect-src 'self'; font-src 'self'; frame-ancestors 'none';
base-uri 'none'; form-action 'self'`, plus `X-Frame-Options: DENY`, `nosniff`,
`Referrer-Policy: no-referrer`, `Cross-Origin-Opener-Policy: same-origin`,
`Cross-Origin-Resource-Policy: same-origin`, HSTS. A test checks every header on every route.

### The UI's packages are pinned and their scripts do not run

`package-lock.json` pins every package; `npm ci --ignore-scripts` installs them; `npm audit`
runs in `task check` (high and above fail). Dependencies kept few: `vue` and `vite` with
`@vitejs/plugin-vue`; the terminal and desktop changes add `@xterm/xterm` and `@novnc/novnc`.

### Where it binds

`LAB_GATE_BIND`, checked as for the SSH gate (loopback or a WireGuard address of the host;
BRAINSTORM Q12). The gate never binds `0.0.0.0`.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a stranger reaches a page | TLS | a listed device certificate is required before HTTP |
| a stolen or lost device | the device | its line removed from `secrets/gate/devices`; and it still needs the member's code |
| a stolen code | login | useless without a listed device; used once |
| guessing codes | login | 5 tries per device, then 15 min locked; codes used once |
| a hostile page drives the session (CSRF) | the member's browser | `SameSite=Strict`, CSRF token, `Origin` checked |
| DNS rebinding | `Host` | `Host` must be `gate.lab.internal`; 421 otherwise |
| clickjacking | frames | `frame-ancestors 'none'`, `X-Frame-Options: DENY` |
| scripts injected into the UI | content | Vue escapes text; `v-html` refused by a lint rule; CSP `script-src 'self'` without `unsafe-inline` or `unsafe-eval` |
| a session cookie stolen and replayed elsewhere | the cookie | `HttpOnly`; bound to the device's certificate fingerprint |
| a secret in an answer | the API | settings filtered by `guard.public` (as the loopback API) |
| the gate on every network | bind | `LAB_GATE_BIND` checked |
| a poisoned UI package | npm | lockfile, `--ignore-scripts`, `npm audit`, few dependencies |
| huge or slow requests | HTTP | 64 KiB body cap, header and read timeouts |

## Risks

- TOTP seeds are shared secrets: whoever reads `secrets/gate/totp` makes codes. It stays in
  `secrets/` (0600) and is shown once.
- Browsers ask the member to pick a client certificate; on ChromeOS the `.p12` import is a
  documented step. The docs say how.
