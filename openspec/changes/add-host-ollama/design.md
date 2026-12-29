# Design: the host's Ollama for the lab

## Decisions

### One rule, one source, one port

The gateway's firewall gets one rule: from `10.88.0.20` (the services VM) to `<LAB_WAN_GATEWAY>`
(the host's address on `virbr-wan`), TCP 11434, accept. Every other packet from the lab to
the host stays dropped, and nothing from the lab goes to the WAN beyond that address and
port. With the setting at `0` the rule is not written.

*Not taken:* a route from the lab to the host's network, or the services VM on `virbr-wan`.

### Ollama listens on the bridge address only

`OLLAMA_HOST=<LAB_WAN_GATEWAY>:11434` on the host (the member sets it; `lab:ollama:check`
warns when Ollama listens on `0.0.0.0`, since then the LAN reaches it too). Ollama has no
authentication; the bridge address and the gateway's rule are its fence.

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| the lab reaches other host services | the gateway | one rule: one source, one address, one port |
| lab-client or the bastion reach Ollama | the gateway | the rule's source is the services VM only |
| the host's LAN reaches Ollama | the host | `lab:ollama:check` warns when Ollama listens beyond the bridge |
| a kill-switch bypass through the host | routing | the host is not a router for the lab; the rule allows TCP to one port, the host forwards nothing |
