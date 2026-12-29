# Tasks

## 1. Who may come in

- [ ] 1.1 `.env.example`: `LAB_WEB_GATE_PORT=8443`; `LAB_GATE_BIND` shared with the SSH gate
- [ ] 1.2 `task lab:secrets`: the device CA, the gate's certificate for `gate.lab.internal` from the lab CA
- [ ] 1.3 `seiaic-techlab gate device add|remove|list <name>`: a device certificate as `.p12` (its import passphrase printed once), its fingerprint in `secrets/gate/devices`
- [ ] 1.4 `seiaic_techlab/totp.py` (RFC 6238, standard library only) and `gate totp init` (the seed, a QR code in the terminal)

## 2. The gate

- [ ] 2.1 `seiaic_techlab/gate.py`: TLS with required client certificates and the listed fingerprints; login by code; the session bound to the device; CSRF and `Origin`; the `Host` check; the headers
- [ ] 2.2 The lab API mounted behind the session; `seiaic-techlab gate serve`

## 3. The UI

- [ ] 3.1 `src/techlab-ui/`: Vue 3, Vite, the shakespeare-gui layout; views Login, Machines, System
- [ ] 3.2 `task ui:build` into `data/ui/`; `task check` runs the UI's tests and `npm audit`

## 4. Verification

- [ ] 4.1 Red-team samples: a handshake without a certificate, with a certificate of the lab CA instead of the device CA, with a removed device; a code reused, a code from the next window but one, six wrong codes; a request with another `Host`, another `Origin`, no CSRF token; a session cookie with another device's certificate; a `.jsx` file and `v-html` in the UI; a bind of `0.0.0.0`
- [ ] 4.2 On the host: the Chromebook (or a second browser profile) with its `.p12` logs in by code and sees the machines; without the certificate the browser shows a TLS error and the gate's log shows no HTTP request
- [ ] 4.3 `task check` passes
- [ ] 4.4 Docs: `docs/lab/gates.md`, `docs/code/web-gate.md`, glossary pages (web gate, device certificate), AGENTS.md
