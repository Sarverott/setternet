# Security: what is protected, and what is not yet

> [!WARNING]
> **The lab is an early prototype, not secured for real use.** Phase 1 proves one
> property (the kill-switch). Everything else around it is a development demo. Run it
> only on a host you trust, whose network you control.

## Protected, and checked

| Property | How | Checked by |
| -------- | --- | ---------- |
| the lab's traffic leaves only through the tunnel | the gateway forwards from lan to vpn only | `task lab:net-check` |
| no tunnel, no traffic (kill-switch) | the same rule: with wg0 down nothing is allowed | `task lab:net-check` |
| the lab cannot reach the host | the host has no address on `virbr-lab` | `task lab:net-check` (192.168.150.1 blocked) |
| SSH into the lab needs the lab's key | dropbear: no passwords, key `secrets/lab_ed25519` | |
| the gateway's SSH is not open on its WAN | a rule allows only 192.168.150.1, the host | |
| keys never reach git | `secrets/`, `data/images/`, the state are gitignored | GitGuardian on every pull request |
| hostile input to seiaic-techlab is refused | shared checks (`guard`), deny by default | `tests/redteam/` on every commit; bandit (`task scan`) |
| the test peer is not on your LAN | it listens on 192.168.150.1 only, and is not started again after a reboot | |
| the serial consoles are not open to the host's users | `LAB_CONSOLE_MODE` (`.env`, default from `.env.example`): **ssh** (default), no TCP port at all, the console is a pty only libvirt opens; **password**, on 127.0.0.1 but root's password asked (32+ characters, `secrets/console-root.password`, only its hash in the image) | by hand (#33): no listener on 4501/4502 in ssh mode, a shell through `virsh console`; in password mode no shell before login, a wrong password refused |

## Not protected yet

| Weakness | What it means | Plan |
| -------- | ------------- | ---- |
| the console in ssh mode has no password | whoever may use libvirt on the host (the `libvirt` group, root) gets a root shell through `virsh console`; such a user controls the VMs anyway (libvirt access is root-equivalent), and nobody else reaches it | a member's choice: `LAB_CONSOLE_MODE=password` adds the password |
| `.env` and the console password on disk | in password mode, the password is a plain file (0600) | the encrypted store (below) |
| DNS without `LAB_WG_DNS` | the gateway asks the host for names over WAN: what the lab looks up leaks outside the tunnel | DNS through the tunnel by default (TODO, phase 2) |
| keys unencrypted on disk | `secrets/` and the images hold private keys in plain files (mode 0600) | an encrypted store (BOS sarcophag, or the services VM's vault) |
| the lab's key is everyone's key | one SSH key opens every lab machine | a key per machine |
| host keys not checked by the shell scripts | `task lab:ssh` and `net-check.sh` do not remember the machines' host keys (they change with every image); `seiaic-techlab ssh` does pin them | the scripts moved onto `seiaic-techlab ssh`; keys made at build time |
| the gateway's own traffic | the gateway itself may still use WAN (updates, DNS) | to be reviewed with the real upstream |
| no real upstream tried | everything was checked against the local test peer only | TODO, phase 2 |
| the WireGuard tunnel to a company | the lab makes it safe, not allowed: ask your company first | |

Found something else? [.github/SECURITY.md](../../.github/SECURITY.md) says how to report
it privately.
