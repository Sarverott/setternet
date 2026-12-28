# Test peer

A container on the host (alpine + wireguard-tools) that plays the [upstream](upstream.md) while the lab is checked: 10.200.0.1 in the tunnel, listening on 192.168.150.1:51820.

Started by `task lab:peer` only; a real upstream replaces it through `.env`.

**Related:** [upstream](upstream.md), [lab-client](lab-client.md)

**Where:** services/network/compose.yml
