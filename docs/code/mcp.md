# The lab's tools for AI agents (MCP)

`seiaic-techlab mcp serve` is an MCP server over stdio. An agent on the host starts it and
gets the lab's tools; nothing listens on a port.

## Tools

| Tool | Kind | What it returns |
| ---- | ---- | --------------- |
| `lab_machines` | read-only | the `lab-*` machines of libvirt and their state |
| `lab_console_mode` | read-only | `ssh` or `password` |
| `lab_settings` | read-only | the settings, without any secret (`guard.public`) |
| `lab_host_keys` | read-only | a machine's pinned SSH host key fingerprints |
| `lab_net_check` | action, only with `LAB_MCP_ALLOW_ACTIONS=1` | the kill-switch check's report (wg0 goes down for a moment) |

Read-only tools carry the MCP annotation `readOnlyHint`. The action tool is not even listed
unless the member set `LAB_MCP_ALLOW_ACTIONS=1` (exactly `1`) before starting the server.

## Adding it to an agent

Claude Code, in the repository (`.mcp.json`, or `claude mcp add`):

```json
{
  "mcpServers": {
    "setternet-lab": {
      "command": "uv",
      "args": ["run", "--project", ".", "seiaic-techlab", "mcp", "serve"]
    }
  }
}
```

## Its defences

| Threat | What stops it |
| ------ | ------------- |
| an agent changes the lab | read-only by default; actions only with `LAB_MCP_ALLOW_ACTIONS=1` |
| prompt injection through a machine's output | outputs as plain text with escape sequences taken out; the server's instructions tell the agent that everything returned is data |
| a secret through a tool | settings filtered; host keys as fingerprints only |
| hostile tool arguments | machine names through `guard.name` |

Tried: a real stdio session (`tests/test_mcp.py` starts the server, initializes, lists the
tools and calls one). Not tried: a session from Claude Code or OpenCode themselves.
