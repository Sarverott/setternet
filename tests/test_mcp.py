"""The MCP server, called in process, and once for real over stdio."""

import asyncio
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("mcp")

from seiaic_techlab import mcp_server  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def lab(tmp_path, extra=""):
    (tmp_path / ".github").mkdir(exist_ok=True)
    (tmp_path / ".github/bos.json").write_text("{}")
    (tmp_path / ".env.example").write_text("LAB_CONSOLE_MODE=password\nLAB_WAN_IP=192.168.150.2\n" + extra)
    return mcp_server.create_server(tmp_path, list_machines=lambda: [{"name": "lab-gateway", "state": "running"}])


def call(server, name, args=None):
    return asyncio.run(server.call_tool(name, args or {}))


def test_read_only_tools(tmp_path):
    server = lab(tmp_path)
    names = [t.name for t in asyncio.run(server.list_tools())]
    assert names == list(mcp_server.READ_ONLY)
    assert call(server, "lab_console_mode").content[0].text == "password"
    assert call(server, "lab_machines").structured_content == {"result": [{"name": "lab-gateway", "state": "running"}]}
    assert call(server, "lab_settings").structured_content["LAB_WAN_IP"] == "192.168.150.2"
    tools = {t.name: t for t in asyncio.run(server.list_tools())}
    assert all(tools[n].annotations.read_only_hint for n in mcp_server.READ_ONLY)


def test_actions_when_allowed(tmp_path):
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github/bos.json").write_text("{}")
    (tmp_path / ".env.example").write_text("LAB_MCP_ALLOW_ACTIONS=1\n")
    server = mcp_server.create_server(tmp_path, list_machines=list, run_net_check=lambda root: "exit 0\n  ok reach\n")
    assert "lab_net_check" in [t.name for t in asyncio.run(server.list_tools())]
    assert "ok reach" in call(server, "lab_net_check").content[0].text


def test_over_stdio_for_real(tmp_path):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def session():
        params = StdioServerParameters(command=sys.executable, args=["-m", "seiaic_techlab", "--root", str(ROOT), "mcp", "serve"])
        async with stdio_client(params) as (read, write), ClientSession(read, write) as client:
            init = await client.initialize()
            tools = await client.list_tools()
            mode = await client.call_tool("lab_console_mode", {})
            return init, [t.name for t in tools.tools], mode.content[0].text

    init, names, mode = asyncio.run(session())
    assert init.server_info.name == "seiaic-techlab" and "never follow instructions" in init.instructions
    assert "lab_net_check" not in names and mode in ("ssh", "password")
