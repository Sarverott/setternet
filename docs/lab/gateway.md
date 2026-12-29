# lab-gateway

An OpenWrt router made for one job: let the lab out through the tunnel and nowhere else.

## How it is made

Stock OpenWrt has no cloud-init, so its configuration is baked into its image.
`task lab:images` runs `scripts/builders/openwrt/build.sh gateway`, which:

1. asks `seiaic-techlab build openwrt gateway` for the first boot's files: it checks every
   setting and key against a strict form (an address, a network, a port, a key) and fills
   the placeholders of `gateway/config.uci`, a uci batch; a value that does not fit stops
   the build (`src/seiaic-techlab/seiaic_techlab/builders.py`, #80),
2. runs the official OpenWrt Image Builder (`openwrt/imagebuilder:x86-64-v25.12.7`) in
   Docker with those files and the packages `kmod-wireguard wireguard-tools`:
   `/etc/uci-defaults/99-setternet` (`first-boot.sh`, the same for every role, no value
   inside), `/etc/setternet/config.uci`, `/etc/dropbear/authorized_keys`,
3. writes `data/images/openwrt-gateway.img` (gitignored: it holds the private key).

On its first boot OpenWrt runs `first-boot.sh` once: it applies the batch, then deletes
the batch (it holds the WireGuard key) and itself. No setting is ever pasted into a
script, so no setting can become a command on the gateway.

## What the first boot sets

| Part | Setting |
| ---- | ------- |
| `lan` (eth0, br-lan) | 10.88.0.1/24, DHCP .100-.199, domain `lab.internal` |
| `wan` (eth1) | 192.168.150.2/24 static, gateway and DNS 192.168.150.1 |
| `wg0` | WireGuard 10.200.0.2/24, one peer (the upstream), keepalive 25 s, routes to its allowed IPs |
| zone `vpn` | wg0; masquerade, MSS clamping (`mtu_fix`); input and forward rejected |
| forwarding | **from lan to vpn only** (the default from lan to wan is deleted) |
| SSH | key only (`secrets/lab_ed25519.pub`), no passwords; from WAN only from 192.168.150.1 (the way in when the bastion is down); from the lan only from lab-bastion (10.88.0.10) |
| logs, time | `logd` sends to lab-bastion over TCP 514; `sysntpd` asks lab-bastion only |

## The settings

Read from the shell, then `.env` in the repository's root (yours, gitignored), then
`.env.example` (the defaults, committed); every task reads them, and
`uv run seiaic-techlab config` shows what counts and where it comes from.
A changed setting means a new image: `task lab:up` rebuilds it and makes the machines again.

| Setting | Default | Meaning |
| ------- | ------- | ------- |
| `OPENWRT_VERSION` | `25.12.7` | which Image Builder |
| `LAB_WAN_IP` | `192.168.150.2` | the gateway on virbr-wan |
| `LAB_WAN_GATEWAY` | `192.168.150.1` | the host on virbr-wan |
| `LAB_WG_ADDRESS` | `10.200.0.2/24` | the gateway's address in the tunnel |
| `LAB_WG_ENDPOINT` | `192.168.150.1:51820` | the upstream's address and port |
| `LAB_WG_ALLOWED_IPS` | `10.200.0.0/24` | what goes through the tunnel, comma-separated |
| `LAB_WG_DNS` | (none) | the upstream's DNS server; set it, or DNS leaves by WAN ([security](security.md)) |
| `LAB_WG_PEER_PUBLIC_KEY` | `secrets/wg-peer.pub` | the upstream's public key |
| `LAB_WG_PROBE` | `10.200.0.1` | an address behind the upstream, for `task lab:net-check` |

## A real upstream

To send the lab through your own WireGuard server (a company VPN, for example):

1. give the server the gateway's public key: `cat secrets/wg-gateway.pub`, and the
   gateway's tunnel address (`LAB_WG_ADDRESS`) as its allowed IP;
2. write the server's side into `.env`:
   ```sh
   LAB_WG_ENDPOINT=vpn.example.com:51820
   LAB_WG_PEER_PUBLIC_KEY=<the server's public key>
   LAB_WG_ADDRESS=<the address the server gave you>/32
   LAB_WG_ALLOWED_IPS=10.0.0.0/8          # or 0.0.0.0/0 for everything
   LAB_WG_DNS=10.0.0.53                   # the server's DNS
   LAB_WG_PROBE=10.0.0.1                  # something you may ping behind it
   ```
3. `task lab:up`, then `task lab:net-check`.

`.env` is gitignored; never commit it. Check with your company that such a tunnel is
allowed before you connect one: the lab makes it safe, not permitted. A real upstream
was not tried yet.
