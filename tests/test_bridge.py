"""Tests for the public getagenticschema-mcp stdio bridge."""

from __future__ import annotations

import json

import httpx
import pytest

from getagenticschema_mcp.server import call_remote_tool, create_server


def test_server_registers_all_three_tools() -> None:
    mcp = create_server()
    names = set(mcp._tool_manager._tools.keys())
    assert names == {"search_specs", "compare_models", "get_buy_links"}


def test_tool_validation_bounds() -> None:
    mcp = create_server()
    search_fn = mcp._tool_manager._tools["search_specs"].fn
    compare_fn = mcp._tool_manager._tools["compare_models"].fn

    with pytest.raises(ValueError, match="between 1 and 25"):
        search_fn(limit=26)
    with pytest.raises(ValueError, match="between 2 and 5"):
        compare_fn(slugs=["only-one"])


def test_call_remote_tool_forwards_jsonrpc_mocked() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps({"slug": "dewalt-dcf845b", "offers": []}),
                        }
                    ]
                },
            },
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    result = call_remote_tool(
        "get_buy_links",
        {"slug": "dewalt-dcf845b", "unused": None},
        endpoint="https://example.test/mcp",
        client=client,
    )
    assert seen["url"] == "https://example.test/mcp"
    assert seen["body"]["method"] == "tools/call"
    assert seen["body"]["params"] == {"name": "get_buy_links", "arguments": {"slug": "dewalt-dcf845b"}}
    assert result["slug"] == "dewalt-dcf845b"


def test_live_remote_mcp_roundtrip() -> None:
    payload = call_remote_tool("get_buy_links", {"slug": "dewalt-dcf845b"})
    assert payload["slug"] == "dewalt-dcf845b"
    assert len(payload["offers"]) >= 1
    assert "Amazon Associate" in payload["disclosure"]
