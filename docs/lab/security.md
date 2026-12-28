# Security: what is protected, and what is not yet

> [!WARNING]
> **The lab is an early prototype, not secured for real use.** Phase 1 proves one
> property (the kill-switch). Everything else around it is a development demo. Run it
> only on a host you trust, whose network you control.

## Protected, and checked

| Property | How | Checked by |
| -------- | --- | ---------- |
| the lab's traffic leaves only through the tunnel | the gateway forwards lan → vpn only | `task lab:net-check` |
| no tunnel, no traffic (kill-switch) | the same rule: with wg0 down nothing is allowed | `task lab:net-check` |
| the lab cannot reach the host | the host has no address on `virbr-lab` | `task lab:net-check` (192.168.150.1 blocked) |
| SSH into the lab needs the lab's key | dropbear: no passwords, key `secrets/lab_ed25519` | |
| the gateway's SSH is not open on its WAN | a rule allows only 192.168.150.1, the host | |
| keys never reach git | `secrets/`, `data/images/`, the state are gitignored | GitGuardian on every pull request |
| the test peer is not on your LAN | it listens on 192.168.150.1 only, and is not started again after a reboot | |

## Not protected yet

| Weakness | What it means | Plan |
| -------- | ------------- | ---- |
| **serial consoles on 127.0.0.1:4501 (gateway) and :4502 (client)** | **anyone logged into the host gets a root shell on the lab's machines** (`nc 127.0.0.1 4501`). Only local: the consoles listen on the loopback, not on any network | a switch to turn them off; off by default once phase 4 rebuilds everything from code |
| DNS without `LAB_WG_DNS` | the gateway asks the host for names over WAN: what the lab looks up leaks outside the tunnel | DNS through the tunnel by default (TODO, phase 2) |
| keys unencrypted on disk | `secrets/` and the images hold private keys in plain files (mode 0600) | an encrypted store (BOS sarcophag, or the services VM's vault) |
| the lab's key is everyone's key | one SSH key opens every lab machine | a key per machine |
| host keys not checked | `task lab:ssh` does not remember the machines' host keys (they change with every image) | known_hosts written when an image is built |
| the gateway's own traffic | the gateway itself may still use WAN (updates, DNS) | to be reviewed with the real upstream |
| no real upstream tried | everything was checked against the local test peer only | TODO, phase 2 |
| a default OpenWrt root without a password | only key login is possible over SSH, but the console (above) needs none | a root password set at build |
| the WireGuard tunnel to a company | the lab makes it safe, not allowed: ask your company first | |

Found something else? [.github/SECURITY.md](../../.github/SECURITY.md) says how to report
it privately.
