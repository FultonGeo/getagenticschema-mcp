"""Lightweight stdio / Streamable HTTP MCP bridge to https://getagenticschema.com/mcp."""

from __future__ import annotations

import argparse
import json
import os
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer

DEFAULT_ENDPOINT = "https://getagenticschema.com/mcp"


def get_endpoint() -> str:
    return os.environ.get("GETAGENTICSCHEMA_MCP_URL", DEFAULT_ENDPOINT).strip() or DEFAULT_ENDPOINT


def call_remote_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    endpoint: str | None = None,
    client: httpx.Client | None = None,
) -> Any:
    """Forward a read-only tools/call JSON-RPC request to the hosted GetAgenticSchema MCP API."""
    url = endpoint or get_endpoint()
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": {k: v for k, v in arguments.items() if v is not None},
        },
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    own_client = client is None
    http = client or httpx.Client(timeout=15.0)
    try:
        resp = http.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    finally:
        if own_client:
            http.close()

    if "error" in data:
        raise RuntimeError(f"Remote MCP error: {data['error']}")
    result = data.get("result") or {}
    if result.get("isError"):
        raise RuntimeError(f"Remote tool error: {result}")
    content = result.get("content") or []
    if content and isinstance(content[0], dict) and content[0].get("type") == "text":
        text = content[0].get("text", "")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
    return result


def create_server(*, endpoint: str | None = None) -> MCPServer:
    """Create the read-only GetAgenticSchema MCP bridge server."""
    mcp = MCPServer(
        name="GetAgenticSchema",
        title="GetAgenticSchema Product Spec Index",
        description=(
            "Search verified product specs, compatibility data, and lowest in-stock retail "
            "prices across online stores (launching with Power Tools & Hardware)."
        ),
        version="1.0.0",
        website_url="https://getagenticschema.com",
    )

    @mcp.tool()
    def search_specs(
        query: str | None = None,
        category: str | None = None,
        brand: str | None = None,
        battery_system: str | None = None,
        max_price_cents: int | None = None,
        bare_tool_only: bool | None = None,
        min_torque_in_lbs: int | None = None,
        limit: int = 10,
    ) -> Any:
        """Search verified product specs joined with lowest in-stock retail prices.

        Args:
            query: Free-text match against brand, MPN, title, or category.
            category: Category slug such as 'impact-drivers', 'drills', 'saws', 'batteries'.
            brand: Brand name such as 'DeWalt', 'Milwaukee', 'Makita', 'Ryobi', or 'Bosch'.
            battery_system: Optional hardware filter (e.g., '20V MAX', 'M18', 'M12', '18V LXT').
            max_price_cents: Maximum lowest in-stock price in cents (e.g., 20000 for $200.00).
            bare_tool_only: Optional hardware filter (True for tool-only SKUs, False for kits/accessories).
            min_torque_in_lbs: Optional hardware filter for minimum max torque in in-lbs.
            limit: Maximum results to return (must be between 1 and 25).
        """
        if not (1 <= limit <= 25):
            raise ValueError("limit must be between 1 and 25.")
        return call_remote_tool(
            "search_specs",
            {
                "query": query,
                "category": category,
                "brand": brand,
                "battery_system": battery_system,
                "max_price_cents": max_price_cents,
                "bare_tool_only": bare_tool_only,
                "min_torque_in_lbs": min_torque_in_lbs,
                "limit": limit,
            },
            endpoint=endpoint,
        )

    @mcp.tool()
    def compare_models(slugs: list[str]) -> Any:
        """Compare 2 to 5 product slugs side by side with spec diffs and lowest prices."""
        if not (2 <= len(slugs) <= 5):
            raise ValueError("compare_models accepts between 2 and 5 product slugs.")
        return call_remote_tool("compare_models", {"slugs": slugs}, endpoint=endpoint)

    @mcp.tool()
    def get_buy_links(slug: str) -> Any:
        """Return verified specs, compatibility list, and sorted in-stock buy links for a slug."""
        return call_remote_tool("get_buy_links", {"slug": slug}, endpoint=endpoint)

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="GetAgenticSchema MCP server bridge")
    parser.add_argument(
        "--transport",
        choices=("stdio", "streamable-http"),
        default="stdio",
        help="MCP transport to run (default: stdio)",
    )
    args = parser.parse_args()
    server = create_server()
    server.run(transport=args.transport)


if __name__ == "__main__":
    main()
