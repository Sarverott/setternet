# virbr-wan, virbr-lab, virbr-mgmt

The lab's three libvirt networks: **wan** (192.168.150.0/24, NAT, only the gateway is on it), **lab** (10.88.0.0/24, isolated, the gateway is its router), **mgmt** (10.99.0.0/24, isolated, the host and later the dev VM).

**Related:** [lab](lab.md), [lab-gateway](lab-gateway.md)

**Where:** services/network/main.tf; docs/lab/architecture.md
