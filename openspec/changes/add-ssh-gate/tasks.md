# Tasks

## 1. Settings and keys

- [ ] 1.1 `.env.example`: `LAB_GATE_BIND` (default `127.0.0.1`), `LAB_SSH_GATE_PORT=2200`; the bind check (loopback or a WireGuard address of the host; never every address)
- [ ] 1.2 `task lab:secrets`: `secrets/gate/ssh_host_ed25519` (0600)
- [ ] 1.3 `seiaic-techlab gate ssh add|remove|list`: one public key of an allowed type, options refused, the restricted prefix written, `secrets/gate/authorized_keys` (0600)

## 2. The gate

- [ ] 2.1 `services/gates/ssh/sshd_config` (generated from settings) and `setternet-ssh-gate.service`
- [ ] 2.2 `task gates:install` (sudo, Sett): the account `labgate` (nologin), the unit, the files under `/etc/setternet/gate/`; `task gates:check` without sudo reports what is there

## 3. Verification

- [ ] 3.1 A test parses the generated configuration and fails on any line weaker than the design's
- [ ] 3.2 Red-team samples: a key line with `command=` or `permitopen=` smuggled in, an RSA or DSA key, two keys in one line, a name with `:` or a newline, a bind of `0.0.0.0`, `::` or a LAN address
- [ ] 3.3 On the host (after Sett's install): a jump to `lab-services` works; a password is refused; `ssh labgate@gate` gives no shell; `-W 1.1.1.1:443`, `-W 127.0.0.1:22`, `-L` to the host's ports and `-R` are refused; a removed key is refused
- [ ] 3.4 `task check` passes
- [ ] 3.5 Docs: `docs/lab/gates.md`, a glossary page (gate), AGENTS.md's commands
