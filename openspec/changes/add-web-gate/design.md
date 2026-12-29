# Design: the web gate

## Context

The bastion (`add-bastion`) runs the gates; the host forwards its gate ports to it over
`virbr-ctl`, as for the SSH gate (`add-ssh-gate`). libvirt lives on the host, so the
lab's state comes from the host's read-only API.

```mermaid
flowchart LR
    device["member's device<br/>browser, device certificate"]
    fwd["host<br/>127.0.0.1:8443, gate forward"]
    gate["web gate on lab-bastion<br/>10.77.0.10:8443"]
    api["host's lab API<br/>10.77.0.1:8750, read-only"]
    device ---|"TLS with client certificate, then password"| fwd
    fwd ---|"virbr-ctl, bytes only"| gate
    gate ---|"token from the vault"| api
```

## Decisions

### TLS ends on the bastion

The host's forward copies bytes; the TLS session runs from the browser to the gate on the
bastion, so the host never sees the device's certificate exchange in the clear or the
member's password. The gate's certificate is for `gate.lab.internal`, from the lab CA (its
name constraint allows it); the device imports the lab CA once and points the name at
`127.0.0.1` or the host's WireGuard address. `Host` must be `gate.lab.internal` (or 421).

### Two things: the device and the member

1. **The device:** TLS requires a client certificate signed by the device CA whose
   fingerprint is listed, not revoked, in the device registry. Without it the handshake
   fails: no page, no error page, no version.
2. **The member:** a password, hashed with scrypt (standard library, n=2^15, r=8, p=1) in the
   vault. `gate password set` generates one of 32 printable characters (as for the consoles)
   or takes the member's own of at least 16; it is never stored or logged in the clear.
   Five wrong passwords lock the device's login for 15 minutes.

TOTP, FIDO and passkeys wait (Q13) and are kept in TODO under *Later*; the device
certificate already ties the session to hardware the member holds.

*Not taken:* the bearer token in the browser, where any injected script would read it.

### The session lives in a cookie the page cannot read

`__Host-techlab` (random 256 bits, `Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/`), kept
on the gate with the device's fingerprint: a cookie presented over another device's
handshake is refused and the session ends. 12 h at most, 30 min idle. Requests that change
state carry `X-CSRF-Token`, and their `Origin` must be the gate's own.

### The host's API, for the bastion only

`api serve` keeps refusing every address but the loopback, with one exception: `10.77.0.1`
(the host on `virbr-ctl`), where only the bastion lives. Its token is in the vault; the gate
asks it for machines, settings (filtered) and console mode, nothing that changes the lab.

### The UI: Vue templates, no JSX, nothing from elsewhere

`src/techlab-ui/` holds Vue 3 single-file components with `<template>` and `<script setup>`
(JavaScript; a test refuses `.jsx`/`.tsx` files and JSX plugins). Components follow
shakespeare-gui's layout: `<Part>/_index.vue` (the view), `_controller.js` (its logic),
`_setup.json` (its settings). Views first taken from Laufeison's set: **Machines** and
**System**. Laufeison is the reference, not the code: its local shell bridge, its file routes
that read and write any path, and its passwords in YAML are not taken.

Vite compiles the templates ahead of time, so the runtime needs no `eval`. The UI is built on
the host (`task ui:build`) and copied into the bastion's image; every file comes from the gate.

### A strict policy for the page

`Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self';
img-src 'self' data:; connect-src 'self'; font-src 'self'; frame-ancestors 'none';
base-uri 'none'; form-action 'self'`, plus `X-Frame-Options: DENY`, `nosniff`,
`Referrer-Policy: no-referrer`, `Cross-Origin-Opener-Policy: same-origin`,
`Cross-Origin-Resource-Policy: same-origin`, HSTS. A test checks every header on every route.

### The UI's packages are pinned and their scripts do not run

`package-lock.json` pins every package; `npm ci --ignore-scripts`; `npm audit` in `task check`
(high and above fail). Few dependencies: `vue`, `vite`, `@vitejs/plugin-vue`; the terminal and
desktop changes add `@xterm/xterm` and `@novnc/novnc`.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a stranger reaches a page | TLS | a listed device certificate before HTTP |
| a stolen or lost device | the device | `device remove`; and it still needs the password |
| a stolen password | login | useless without a listed device |
| guessing passwords | login | 5 tries per device, then 15 min locked; scrypt |
| the host reads the password | the forward | TLS ends on the bastion; the forward copies bytes |
| a hostile page drives the session (CSRF) | the browser | `SameSite=Strict`, CSRF token, `Origin` checked |
| DNS rebinding | `Host` | `gate.lab.internal` only; 421 otherwise |
| clickjacking | frames | `frame-ancestors 'none'`, `X-Frame-Options: DENY` |
| scripts injected into the UI | content | Vue escapes text; `v-html` refused by a lint rule; CSP without `unsafe-inline` or `unsafe-eval` |
| a session cookie replayed elsewhere | the cookie | `HttpOnly`; bound to the device's certificate |
| the host's API reached by anything else | `10.77.0.1:8750` | `virbr-ctl` has two members; the token |
| the gate on every network | the forward | loopback by default, WireGuard optional |
| a poisoned UI package | npm | lockfile, `--ignore-scripts`, `npm audit`, few dependencies |
| huge or slow requests | HTTP | 64 KiB body cap, header and read timeouts |
