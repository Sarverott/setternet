# Architecture of the lab

The lab is protected by its shape: machines are placed on networks so that the only
way out is the one that is wanted. This page is that shape.

## The machines

| Machine | What | Image | Memory |
| ------- | ---- | ----- | ------ |
| **lab-gateway** | the router between the lab and the world, the end of the tunnel | OpenWrt 25.12.7, `scripts/builders/openwrt/gateway/` | 256 MB |
| **lab-client** | a stand-in guest, where the dev VM will stand; used by the checks | OpenWrt 25.12.7, `scripts/builders/openwrt/client/` | 128 MB |
| *test peer* | a stand-in upstream: a container on the host, not a VM | `alpine:3` + wireguard-tools, `services/network/compose.yml` | |

Later phases add the services VM (Debian + Podman) and the dev VM (Parrot OS):
[devlog/ROADMAP.md](../devlog/ROADMAP.md).

## The networks

| libvirt network | Bridge | Addresses | Who is on it | Way out |
| --------------- | ------ | --------- | ------------ | ------- |
| setternet-wan | `virbr-wan` | 192.168.150.0/24, host .1, gateway .2 | the host, lab-gateway | NAT through the host's uplink |
| setternet-lab | `virbr-lab` | 10.88.0.0/24, gateway .1, client .50, DHCP .100-.199 | lab-gateway, the lab's machines | none: isolated, the host has no address here |
| setternet-mgmt | `virbr-mgmt` | 10.99.0.0/24, host .1 | the host (later: the dev VM's second card) | none: isolated |
| (tunnel) | `wg0` on the gateway | 10.200.0.0/24, peer .1, gateway .2 | lab-gateway, the upstream | it *is* the way out |

```
                          ┌──────────────── host ────────────────┐
                          │  uplink (your LAN)                    │
                          │     ▲ NAT                             │
                          │  virbr-wan 192.168.150.1              │
                          │     │            test peer :51820 ◄─┐ │
                          └─────┼───────────────────────────────┼─┘
                                │ eth1 192.168.150.2            │ UDP
                       ┌────────┴────────┐                      │
                       │   lab-gateway   │── wg0 10.200.0.2 ────┘
                       └────────┬────────┘
                                │ eth0 (br-lan) 10.88.0.1
                       virbr-lab (isolated)
                                │
                       ┌────────┴────────┐
                       │   lab-client    │ 10.88.0.50, default route → 10.88.0.1
                       └─────────────────┘
```

## Why the shape is the protection

1. The lab's machines have **one network card**, on `virbr-lab`, which has no route to
   anything. Their only router is lab-gateway.
2. lab-gateway forwards traffic from its LAN **only to the `vpn` zone** (wg0). There is
   no rule from LAN to WAN; the one OpenWrt ships is removed at first boot.
3. When wg0 is down, the LAN's traffic has nowhere it is allowed to go, so it is
   dropped: the **kill-switch** needs no script watching the tunnel.
4. The host is not on `virbr-lab` at all, so a lab machine cannot reach the host
   directly either.

What this shape does *not* protect yet: [security.md](security.md).

## Where it is written down

| What | File |
| ---- | ---- |
| networks, pool, VMs | `services/network/main.tf` (OpenTofu, provider `dmacvicar/libvirt` 0.9.9) |
| the gateway's first boot (zones, wg0, DHCP, DNS) | `scripts/builders/openwrt/gateway/uci-defaults.sh` |
| the client's first boot | `scripts/builders/openwrt/client/uci-defaults.sh` |
| how images are built | `scripts/builders/openwrt/build.sh` |
| the test peer | `services/network/compose.yml` |
| the tasks | `services/Taskfile.yml`, `services/network/Taskfile.yml` |

The disks live in a libvirt pool at `/var/lib/libvirt/images/setternet/`: a base volume
per image, as built, and a qcow2 overlay per machine on top of it. A new image means a
new base, so new overlays and new machines (`replace_triggered_by`).
