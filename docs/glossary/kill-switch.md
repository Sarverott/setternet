# Kill-switch

The rule that the lab has no network at all when its tunnel is down.

Here it is not a script that watches the tunnel: lab-gateway forwards its LAN only to the `vpn` zone (wg0) and never to WAN, so without wg0 the LAN's traffic has nowhere it may go.

**Related:** [armored-pipe](armored-pipe.md), [lab-gateway](lab-gateway.md)

**Where:** scripts/builders/openwrt/gateway/uci-defaults.sh; docs/lab/architecture.md
