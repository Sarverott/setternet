# virbr-wan, virbr-lab, virbr-mgmt, virbr-ctl

The lab's four libvirt networks: **wan** (192.168.150.0/24, NAT, only the gateway is on it), **lab** (10.88.0.0/24, isolated, the gateway is its router), **mgmt** (10.99.0.0/24, isolated, the host and later the dev VM), **ctl** (10.77.0.0/24, isolated, the host and lab-bastion only).

**Related:** [lab](lab.md), [lab-gateway](lab-gateway.md), [lab-bastion](lab-bastion.md)

**Where:** services/network/main.tf; docs/lab/architecture.md
