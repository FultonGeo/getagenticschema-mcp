# GetAgenticSchema MCP Server (`getagenticschema-mcp`)

Open-source, read-only **Model Context Protocol (MCP)** bridge for **[GetAgenticSchema](https://getagenticschema.com)** — a fast, zero-bloat product specification, compatibility, and retail price-comparison index for humans and AI agents.

**Launch vertical:** Power Tools & Hardware — expanding across all buyable online product categories.

## Direct Remote Endpoint (Recommended)

No installation required for clients that support **Streamable HTTP** MCP:

- **MCP Endpoint:** `https://getagenticschema.com/mcp`
- **Discovery Card:** `https://getagenticschema.com/.well-known/mcp.json`
- **Agent Index:** `https://getagenticschema.com/llms.txt`
- **Official MCP Registry ID:** `com.getagenticschema/product-spec-index`
- **Auth:** None (free, read-only)

## Local `stdio` Bridge Installation

For MCP clients that prefer a local `stdio` process (such as Claude Desktop, Cursor, or VS Code):

```json
{
  "mcpServers": {
    "getagenticschema": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/FultonGeo/getagenticschema-mcp", "getagenticschema-mcp"]
    }
  }
}
```

Or run locally with Docker:

```bash
docker build -t getagenticschema-mcp .
docker run -i --rm getagenticschema-mcp
```

Set `GETAGENTICSCHEMA_MCP_URL` only if you want to override the default `https://getagenticschema.com/mcp` endpoint.

## Available Read-Only Tools

| Tool | Description |
| :--- | :--- |
| `search_specs` | Filter products by `query`, `category`, `brand`, `max_price_cents`, and optional vertical filters (`battery_system`, `bare_tool_only`, `min_torque_in_lbs`), `limit` 1–25. |
| `compare_models` | Side-by-side spec comparison matrix for 2–5 product slugs with diff flags, compatibility overlap, and lowest in-stock prices. |
| `get_buy_links` | Full verified specs, manual/source links, compatible items, sorted in-stock retailer offers with direct tagged URLs, UTC `last_checked_at` timestamps, and affiliate disclosure. |

## Disclosures & Compliance

- Affiliate links may earn a commission at no extra cost to you. As an Amazon Associate I earn from qualifying purchases.
- Amazon Associates links are always returned directly (no redirect wrappers).
- Every price includes a UTC `last_checked_at` timestamp; stale Amazon offers (>24 hours) are omitted.
- Full policy details: https://getagenticschema.com/affiliate-disclosure

## License

MIT — Copyright (c) 2026 Nick Fulton (`codfulton@gmail.com`).
