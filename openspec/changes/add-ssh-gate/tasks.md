# Tasks

## 1. The gate on the bastion

- [ ] 1.1 The bastion's image: the account `gate-ssh`, the `Match` block, the authorized keys file regenerated from the device registry
- [ ] 1.2 `seiaic-techlab device key add|remove <device> <public key>`

## 2. The way to it

- [ ] 2.1 `.env.example`: `LAB_SSH_GATE_PORT=2200`, `LAB_GATE_WIREGUARD=0`; the bind check (loopback, or the WireGuard address when turned on)
- [ ] 2.2 `seiaic-techlab gate forward`: fixed target, rate limit per client, the client's address logged; `task gates:up` as a user service

## 3. Verification

- [ ] 3.1 A test parses the bastion's sshd configuration and fails on any line weaker than the design's
- [ ] 3.2 Red-team samples: a key line with `command=` or `permitopen=`, an RSA or DSA key, two keys in one line, a device name that breaks the pattern, a bind of `0.0.0.0`, `::` or a LAN address, a sixth connection in a minute from one address
- [ ] 3.3 On the lab: a jump to `lab-services` through `127.0.0.1:2200` works; a password is refused; `ssh gate-ssh@...` gives no shell; `-W 1.1.1.1:443`, `-W 10.77.0.1:8750`, `-W 10.88.0.20:443` and `-R` are refused; a removed device's key is refused
- [ ] 3.4 `task check` passes
- [ ] 3.5 Docs: `docs/lab/gates.md`, a glossary page (gate), AGENTS.md's commands
