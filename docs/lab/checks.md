# The checks: `task lab:net-check`

The "done when" of phase 1, run from lab-client, the machine that stands where your dev
VM will stand (`services/network/net-check.sh`).

## What it does

1. waits up to 90 s for each machine to answer SSH (right after `task lab:up` they are
   still booting);
2. **with the tunnel up**, pings three addresses;
3. brings `wg0` down on the gateway, pings the same three again;
4. brings `wg0` up again.

| Address | Tunnel up | wg0 down | What it proves |
| ------- | --------- | -------- | -------------- |
| `10.200.0.1` (`LAB_WG_PROBE`) | **reach** | block | the tunnel works, and only the tunnel |
| `192.168.150.1` (the host on WAN) | block | block | the lab cannot use the gateway's WAN, nor reach the host |
| `1.1.1.1` (the internet) | block | block | nothing leaves except through the tunnel |

A `reach` is tried up to 5 times, as a restarted peer needs a new WireGuard handshake
first. A `block` is tried once: more tries could only make it pass wrongly. The task
fails when any line says `FAIL`.

## Reading a failure

| Line | Likely cause |
| ---- | ------------ |
| `FAIL reach 10.200.0.1` | no tunnel: the test peer is not running (`task lab:peer`), or no handshake (`task lab:ssh -- gateway wg show`) |
| `FAIL block 192.168.150.1` or `1.1.1.1` | **the kill-switch is broken**: a forwarding from lan to wan exists (`task lab:ssh -- gateway uci show firewall`) |
| "lab-gateway does not answer" | the lab is not up, or still booting: `task lab:up`, then `virsh -c qemu:///system list` |
| "lab-client does not answer" | the client is off (`with_client = false`), or the gateway's LAN is down |

More in [troubleshooting.md](troubleshooting.md).

## Against a real upstream

Set `LAB_WG_PROBE` to an address behind it that answers pings. The WAN and internet
probes stay the same: they must be blocked whatever the upstream is.
