"""MCP plug: lets a loadout borrow tools from an MCP server (a program that offers tools over stdio).

A loadout names them as  mcp:<server>/<tool>  and says how to start each server:

    mcp_servers:
      notes: {command: [python, my_server.py]}
    tools:
      - mcp:notes/search

Every MCP tool has the test kind "mcp", so scope.yaml must allow it, and it asks the operator
on every call while "mcp" is in needs_approval. The scope guard can't see inside someone
else's program, so the server must run inside the sandbox (no internet) like everything else.
"""

from __future__ import annotations

import json
import re
import selectors
import subprocess

TIMEOUT = 60


class MCPServer:
    """One running MCP server, spoken to with newline-delimited JSON-RPC over stdin/stdout."""

    def __init__(self, command: list[str]):
        # Unbuffered: a buffered reader could hold an answer the select() below never sees, and hang.
        self.proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
        self._id = 0
        self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "ai-security-lab", "version": "1"}})
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _send(self, msg: dict) -> None:
        self.proc.stdin.write((json.dumps(msg) + "\n").encode())

    def request(self, method: str, params: dict) -> dict:
        self._id += 1
        self._send({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params})
        sel = selectors.DefaultSelector()
        sel.register(self.proc.stdout, selectors.EVENT_READ)
        while True:  # skip the server's own notifications until our answer arrives
            if not sel.select(TIMEOUT):
                raise TimeoutError(f"MCP server gave no answer to {method} within {TIMEOUT}s")
            line = self.proc.stdout.readline()
            if not line:
                raise ConnectionError("MCP server stopped")
            msg = json.loads(line)
            if msg.get("id") == self._id:
                if "error" in msg:
                    raise RuntimeError(f"MCP error: {msg['error'].get('message')}")
                return msg["result"]


def mcp_tools(server_name: str, command: list[str], wanted: list[str]):
    """Start a server and wrap the wanted tools as lab Tools (kind 'mcp')."""
    from .tools import Tool, _truncate  # tools.py imports this module, so import late
    server = MCPServer(command)
    offered = {t["name"]: t for t in server.request("tools/list", {}).get("tools", [])}
    missing = [w for w in wanted if w not in offered]
    if missing:
        raise ValueError(f"MCP server '{server_name}' has no tool {', '.join(missing)}. "
                         f"It offers: {', '.join(offered)}")

    def make(tool_name: str):
        def call(runner, args: dict) -> str:
            res = server.request("tools/call", {"name": tool_name, "arguments": args})
            text = "\n".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
            return _truncate(("ERROR: " if res.get("isError") else "") + (text or json.dumps(res)))
        return call

    # Models only accept names of letters, digits, _ and -, so mcp:notes/search is shown as mcp_notes_search.
    return [Tool(re.sub(r"[^A-Za-z0-9_-]", "_", f"mcp_{server_name}_{w}")[:64], "mcp", offered[w].get("description", ""),
                 offered[w].get("inputSchema") or {"type": "object", "properties": {}}, make(w)) for w in wanted]
