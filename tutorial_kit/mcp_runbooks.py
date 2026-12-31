"""A tiny stdio MCP server shared by the OpenAI and Claude MCP demos.

Run directly (``python tutorial_kit/mcp_runbooks.py``) or let either SDK launch it
over stdio. Uses the MCP Python SDK v2 ``MCPServer`` API (formerly FastMCP).
"""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer

RUNBOOKS: dict[str, str] = {
    "checkout": (
        "Checkout runbook: check database connection pool saturation first; "
        "if p99 latency > 2s and pool usage > 95%, restart the checkout service "
        "only after operator approval. Verify /health and error rate after restart."
    ),
    "payments": (
        "Payments runbook: confirm the payment processor status page before touching "
        "the service. Never restart during an active settlement window; escalate to "
        "the payments on-call lead."
    ),
    "search": (
        "Search runbook: check index freshness and query latency dashboards. "
        "Scale read replicas before restarting; restart only if the index is corrupt."
    ),
}

server = MCPServer(
    "tutorial-runbooks",
    instructions="Read-only operations runbooks for the tutorial's fictional services.",
)


@server.tool()
def lookup_runbook(service: str) -> str:
    """Return the on-call runbook for a service (checkout, payments, or search)."""
    key = service.strip().lower()
    if key not in RUNBOOKS:
        return f"No runbook found for {service!r}. Known services: {', '.join(sorted(RUNBOOKS))}."
    return RUNBOOKS[key]


if __name__ == "__main__":
    server.run(transport="stdio")
