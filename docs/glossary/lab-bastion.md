# lab-bastion

The lab's entry: an Alpine machine on `virbr-lab` (10.88.0.10) and `virbr-ctl` (10.77.0.10), the SSH router, log collector and time source of the lab, with the vault of its produced secrets.

Every SSH to a lab machine jumps through it, and the machines take SSH from its address only. It files their logs by the address they come from and serves them NTP. In console mode bastion it opens their serial consoles on 10.77.0.1, a network only it and the host share. It is also the minimal dev machine. Its host key is made on the host and pinned before it boots.

**Related:** [lab-services](lab-services.md), [lab-gateway](lab-gateway.md), [lab-networks](lab-networks.md), [kill-switch](kill-switch.md)

**Where:** scripts/builders/alpine/; services/bastion/main.tf; docs/lab/bastion.md
