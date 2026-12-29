# The web gate: the lab's API and UI from outside the lab

## Why

Sett decided (Q11, changelog phase 4) that the lab is "solid compound controlled by
webservers api and with web ui to access it from outside (noVNC, xterm)", with SSH as the
second gate and no other open ports. The gates run on the bastion (Q15), are reached on the
host's `127.0.0.1` by default with the WireGuard address as an option (Q12), and for now let
a device in by its certificate and the member by a password (Q13). This change makes the web
gate itself; terminals and desktops come in `add-web-terminals` and `add-web-desktops`.

## What Changes

- `seiaic-techlab gate serve` on the bastion: the UI and the gate's API over HTTPS on
  `10.77.0.10:8443`; the host's `gate forward` carries it to `127.0.0.1:8443` (and the
  WireGuard address when turned on), as for the SSH gate.
- Who may come in: a device certificate from the device CA, listed in the device registry
  (`add-device-registry`), then the member's password. Without a listed certificate the TLS
  handshake fails and no HTTP is spoken.
- A session cookie after login (`__Host-` prefix, `Secure`, `HttpOnly`, `SameSite=Strict`),
  bound to the device, 12 h at most, 30 min idle; a CSRF token on every request that changes state.
- The lab's state comes from the host's read-only API, which now also listens on
  `10.77.0.1:8750` for the bastion (its token in the vault).
- The UI: Vue 3 single-file components with templates, **no JSX**, built by Vite into static
  files; laid out like shakespeare-gui (`<Part>/_index.vue`, `_controller.js`, `_setup.json`);
  first views from Laufeison's set: Machines and System. A strict Content-Security-Policy.

## Capabilities

### New Capabilities

- `web-gate`: The lab's API and UI reachable from a member's device over HTTPS, only with a
  listed device certificate and the member's password.

### Modified Capabilities

- `lab-api`: the read-only API also listens on the control network's host address, for the
  bastion only.

## Out of scope

Terminals and desktops (their own changes); actions that change the lab through the gate;
several members with roles; TOTP, FIDO and passkeys (Q13: later, kept in TODO); the docs as
an Astro site (later).

## Impact

`seiaic_techlab/{gate,api,cli}.py`, `src/techlab-ui/` (Vue, Vite), `package.json`, the bastion's
image, `scripts/lab-secrets.sh` (the device CA, the gate's certificate), `.env.example`, tests
and red-team samples (Python and the UI), `docs/lab/gates.md`, `docs/code/web-gate.md`,
glossary pages, AGENTS.md.

Threats it stands against: a stranger reaching any page, a stolen device without the
password, a stolen password without the device, guessing passwords, a hostile page driving
the member's session (CSRF, clickjacking, DNS rebinding), scripts injected into the UI, a gate
on every network of the host, a supply-chain swap in the UI's packages, the host's API
reached by anything but the bastion.
