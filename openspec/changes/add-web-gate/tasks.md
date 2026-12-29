# Tasks

## 1. Who may come in

- [ ] 1.1 `.env.example`: `LAB_WEB_GATE_PORT=8443` (the WireGuard option and the bind check shared with the SSH gate)
- [ ] 1.2 `task lab:secrets`: the device CA, the gate's certificate for `gate.lab.internal` from the lab CA
- [ ] 1.3 `seiaic-techlab gate password set` (generated 32 characters, or the member's own of 16+), scrypt in the vault

## 2. The gate

- [ ] 2.1 `seiaic_techlab/gate.py`: TLS with required client certificates listed in the device registry; login by password with the lockout; the session bound to the device; CSRF and `Origin`; the `Host` check; the headers
- [ ] 2.2 `api serve` also on `10.77.0.1` (the only exception to the loopback); the gate reads it with the token from the vault
- [ ] 2.3 `gate forward` carries 8443 as it carries 2200

## 3. The UI

- [ ] 3.1 `src/techlab-ui/`: Vue 3, Vite, the shakespeare-gui layout; views Login, Machines, System
- [ ] 3.2 `task ui:build`; the built UI baked into the bastion's image; `task check` runs the UI's tests and `npm audit`

## 4. Verification

- [ ] 4.1 Red-team samples: a handshake without a certificate, with a certificate of the lab CA instead of the device CA, with a revoked device; six wrong passwords; a request with another `Host`, another `Origin`, no CSRF token; a session cookie over another device's handshake; a `.jsx` file and `v-html` in the UI; `api serve` asked for `0.0.0.0` or `10.88.0.1`; the password searched in logs
- [ ] 4.2 On the lab: a browser with its device's `.p12` logs in and sees the machines through `127.0.0.1:8443`; without the certificate the browser shows a TLS error and the gate's log shows no HTTP request
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/lab/gates.md`, `docs/code/web-gate.md`, glossary pages (web gate, device certificate), AGENTS.md
