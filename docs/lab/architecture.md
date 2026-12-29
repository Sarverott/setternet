# Architecture of the lab

The lab is protected by its shape: machines are placed on networks so that the only
way out is the one that is wanted. This page is that shape.

## The machines

| Machine | What | Image | Memory |
| ------- | ---- | ----- | ------ |
| **lab-gateway** | the router between the lab and the world, the end of the tunnel | OpenWrt 25.12.7, `scripts/builders/openwrt/gateway/` | 256 MB |
| **lab-client** | a stand-in guest, where the dev VM will stand; used by the checks | OpenWrt 25.12.7, `scripts/builders/openwrt/client/` | 128 MB |
| **lab-bastion** | the entry: SSH router, logs, time, vault, consoles in mode bastion ([bastion.md](bastion.md)) | Alpine 3.25, `scripts/builders/alpine/` | 1 GB |
| **lab-services** | the services' machine, rootless Podman ([services-vm.md](services-vm.md)) | Debian 13, `scripts/builders/debian/` | 4 GB |
| *test peer* | a stand-in upstream: a container on the host, not a VM | `alpine:3` + wireguard-tools, `services/network/compose.yml` | |

A later phase adds the dev VM (Parrot OS):
[devlog/ROADMAP.md](../devlog/ROADMAP.md).

## The networks

| libvirt network | Bridge | Addresses | Who is on it | Way out |
| --------------- | ------ | --------- | ------------ | ------- |
| setternet-wan | `virbr-wan` | 192.168.150.0/24, host .1, gateway .2 | the host, lab-gateway | NAT through the host's uplink |
| setternet-lab | `virbr-lab` | 10.88.0.0/24, gateway .1, bastion .10, services .20, client .50, DHCP .100-.199 | lab-gateway, the lab's machines | none: isolated, the host has no address here |
| setternet-mgmt | `virbr-mgmt` | 10.99.0.0/24, host .1 | the host (later: the dev VM's second card) | none: isolated |
| setternet-ctl | `virbr-ctl` | 10.77.0.0/24, host .1, bastion .10 | the host and lab-bastion, nobody else | none: isolated, no DHCP, no DNS |
| (tunnel) | `wg0` on the gateway | 10.200.0.0/24, peer .1, gateway .2 | lab-gateway, the upstream | it *is* the way out |

```mermaid
flowchart TB
    subgraph host["host"]
        uplink["uplink: your LAN"]
        wan["virbr-wan 192.168.150.1<br/>NAT"]
        peer["test peer<br/>192.168.150.1:51820/udp"]
        uplink --- wan
    end
    gateway["lab-gateway<br/>eth1 192.168.150.2<br/>eth0 (br-lan) 10.88.0.1<br/>wg0 10.200.0.2"]
    labnet["virbr-lab: isolated, the host has no address here"]
    client["lab-client 10.88.0.50<br/>default route via 10.88.0.1"]
    services["lab-services 10.88.0.20"]
    bastion["lab-bastion<br/>eth0 10.88.0.10<br/>eth1 10.77.0.10"]
    ctl["virbr-ctl 10.77.0.1<br/>the host and the bastion only"]
    wan ---|"eth1"| gateway
    gateway ===|"wg0, UDP to the peer"| peer
    gateway ---|"eth0"| labnet
    labnet --- client
    labnet --- services
    labnet --- bastion
    host --- ctl
    ctl ---|"SSH in, consoles"| bastion
```

## Why the shape is the protection

1. The lab's machines have **one network card**, on `virbr-lab`, which has no route to
   anything. Their only router is lab-gateway.
2. lab-gateway forwards traffic from its LAN **only to the `vpn` zone** (wg0). There is
   no rule from LAN to WAN; the one OpenWrt ships is removed at first boot.
3. When wg0 is down, the LAN's traffic has nowhere it is allowed to go, so it is
   dropped: the **kill-switch** needs no script watching the tunnel.
4. The host is not on `virbr-lab` at all, so a lab machine cannot reach the host
   directly either. The host's one way in is `virbr-ctl`, which it shares with lab-bastion
   only; the machines take SSH from the bastion only (`task setup:firewall` keeps the host's
   address there from answering on other networks).

What this shape does *not* protect yet: [security.md](security.md).

## Where it is written down

| What | File |
| ---- | ---- |
| networks, pool, VMs | `services/network/main.tf` (OpenTofu, provider `dmacvicar/libvirt` 0.9.9) |
| the gateway's settings (zones, wg0, DHCP, DNS) | `scripts/builders/openwrt/gateway/config.uci` |
| the client's settings | `scripts/builders/openwrt/client/config.uci` |
| the first boot that applies them, the same for both | `scripts/builders/openwrt/first-boot.sh` |
| the values checked and filled in | `src/seiaic-techlab/seiaic_techlab/builders.py` |
| how images are built | `scripts/builders/openwrt/build.sh` |
| lab-services (image, seed, machine) | `scripts/builders/debian/`, `services/services-vm/main.tf` |
| lab-bastion (image, seed, machine, its three disks) | `scripts/builders/alpine/`, `services/bastion/main.tf` |
| the image tool both use (libguestfs in a container) | `scripts/builders/guestfs/Dockerfile` |
| the host's rules for virbr-ctl | `scripts/setup/host-firewall.nft` (`task setup:firewall`) |
| the test peer | `services/network/compose.yml` |
| the tasks | `services/Taskfile.yml`, `services/network/Taskfile.yml` |

The disks live in a libvirt pool at `/var/lib/libvirt/images/setternet/`: a base volume
per image, as built, and a qcow2 overlay per machine on top of it. A new image means a
new base, so new overlays and new machines (`replace_triggered_by`).
