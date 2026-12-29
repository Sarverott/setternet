# The lab's tools for AI agents over MCP

## Why

Agents (Claude Code, OpenCode) can use the lab through the Model Context Protocol instead of a shell. Their tools must be few, described and read-only unless the member allows more.

## What Changes

- `seiaic-techlab mcp serve`: an MCP server over stdio with read-only tools: lab status, console mode, settings without secrets, machines.
- Action tools (net-check, which takes wg0 down) only with `LAB_MCP_ALLOW_ACTIONS=1`.
- Tool inputs checked like CLI inputs; tool outputs marked as data.

## Capabilities

### New Capabilities

- `lab-mcp`: Read-only lab tools for AI agents over MCP; actions only when allowed.

### Modified Capabilities

None.

## Out of scope

MCP over HTTP (stdio only, the agent runs on the host), resources and prompts.

## Impact

Code in `src/seiaic-techlab/seiaic_techlab/`, its tests and red-team samples in `tests/`, docs in
`docs/code/` and the glossary.
