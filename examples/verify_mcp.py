"""Verify connectivity and tool execution against the hosted AutoMarketAPI MCP Server.

Usage:
    python examples/verify_mcp.py

Set AUTOMARKET_API_KEY in your environment to also run authenticated
`list_markets` and `search_vehicles` tool calls:
    export AUTOMARKET_API_KEY="ama_live_YOUR_API_KEY"
    python examples/verify_mcp.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

MCP_ENDPOINT = os.environ.get("AUTOMARKET_MCP_URL", "https://api.automarketapi.com/mcp")
API_KEY = os.environ.get("AUTOMARKET_API_KEY", "").strip()


def post_jsonrpc(
    method: str,
    params: dict[str, Any] | None = None,
    req_id: int | None = 1,
    api_key: str = "",
) -> tuple[int, dict[str, Any] | None]:
    """Send a JSON-RPC 2.0 request or notification to the hosted MCP endpoint."""
    payload: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        payload["params"] = params
    if req_id is not None:
        payload["id"] = req_id

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "automarketapi-mcp-verify/2.0.0",
    }
    if api_key:
        headers["X-API-Key"] = api_key

    request = urllib.request.Request(
        MCP_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8").strip()
            return response.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"HTTP {exc.code} calling {method}: {raw}") from exc


def main() -> int:
    print(f"Target MCP endpoint: {MCP_ENDPOINT}")

    # 1. Initialize MCP session
    status, init_resp = post_jsonrpc(
        "initialize",
        params={
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "automarketapi-verify", "version": "2.0.0"},
        },
        req_id=1,
        api_key=API_KEY,
    )
    server_info = (init_resp or {}).get("result", {}).get("serverInfo", {})
    print(f"[1/4] initialize -> HTTP {status} | server={server_info}")

    # 2. Send initialized notification (expects HTTP 202 empty body)
    status, _ = post_jsonrpc("notifications/initialized", params={}, req_id=None, api_key=API_KEY)
    print(f"[2/4] notifications/initialized -> HTTP {status}")

    # 3. List available MCP tools
    status, tools_resp = post_jsonrpc("tools/list", params={}, req_id=2, api_key=API_KEY)
    tools = (tools_resp or {}).get("result", {}).get("tools", [])
    tool_names = [t.get("name") for t in tools]
    print(f"[3/4] tools/list -> HTTP {status} | tools={tool_names}")

    # 4. Run live tool calls if AUTOMARKET_API_KEY is set
    if not API_KEY or API_KEY == "ama_live_YOUR_API_KEY":
        print(
            "\n[4/4] Skipping live tools/call checks because AUTOMARKET_API_KEY is not set.\n"
            "      Get a free 7-day trial key (2,000 requests) at https://automarketapi.com\n"
            "      and rerun with AUTOMARKET_API_KEY=ama_live_YOUR_API_KEY."
        )
        return 0

    _, markets_resp = post_jsonrpc(
        "tools/call",
        params={"name": "list_markets", "arguments": {}},
        req_id=3,
        api_key=API_KEY,
    )
    print("\n[4a] list_markets result:")
    print(json.dumps(markets_resp, indent=2)[:1200])

    _, search_resp = post_jsonrpc(
        "tools/call",
        params={
            "name": "search_vehicles",
            "arguments": {
                "make": "Porsche",
                "model": "911",
                "country": "DE",
                "sort_by": "price_asc",
                "limit": 2,
            },
        },
        req_id=4,
        api_key=API_KEY,
    )
    print("\n[4b] search_vehicles (Porsche 911 in DE, limit=2) result:")
    print(json.dumps(search_resp, indent=2)[:1600])
    return 0


if __name__ == "__main__":
    sys.exit(main())
