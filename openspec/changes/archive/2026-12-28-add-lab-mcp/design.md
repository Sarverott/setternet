# Design: the lab's tools for ai agents over mcp

## Threats

| Threat | Where it enters | What stops it |
| ------ | --------------- | ------------- |
| an agent changes the lab | tool calls | read-only by default, actions behind a setting |
| prompt injection through tool output | machine output | outputs returned as plain data, never as instructions |
| secrets through a tool | settings | the same filter as the API |

## Decisions

- Built on the shared checks of `guard` (change `add-blue-team-checks`), so every part refuses
  the same hostile inputs the same way.
- Its library is an optional extra, imported inside the functions that use it; tests fake it.
