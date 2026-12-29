# lab-services

The lab's services VM: Debian 13 with rootless Podman on `virbr-lab` at 10.88.0.20, behind the gateway's kill-switch.

It is the machine the lab's services run on (Traefik, LiteLLM, Gitea), each as a container of the user `svc`, never as root. Its image is baked on the host with no setting inside; its address and keys come with a checked cloud-init seed, and its host key is pinned before it ever boots.

**Related:** [lab-gateway](lab-gateway.md), [kill-switch](kill-switch.md), [lab-networks](lab-networks.md)

**Where:** scripts/builders/debian/; services/services-vm/main.tf; docs/lab/services-vm.md
