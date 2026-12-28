# Design: remote commands on the lab's machines over ssh

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| a machine impersonated on the gateway's address | the network | host keys pinned; unknown and changed keys refused |
| command injection through an argument | CLI, API, MCP | argument lists, each quoted with shlex; no shell string is built from input |
| a hung command or a flood of output | the machine | timeout, output cap |
| the key leaked through logs | errors | the key's path is named, its content never; paramiko's own logging off |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
