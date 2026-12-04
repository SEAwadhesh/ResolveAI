"""Zyrovo tools as an MCP server (Model Context Protocol).

Any MCP client (another agent framework, an IDE, a desktop assistant) can use the same tools the
ResolveAI agents use - with the same ownership rule: every call is scoped to one customer_id.

Run:  python -m resolveai mcp          (stdio transport; `python -m resolveai.mcp_server` also works)
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from resolveai.config import get_settings
from resolveai.store.db import Store
from resolveai.tools.toolkit import Toolkit

mcp = FastMCP("zyrovo-support-tools")
_toolkit: Toolkit | None = None


def toolkit() -> Toolkit:
    global _toolkit
    if _toolkit is None:
        s = get_settings()
        retriever = None
        try:
            from resolveai.rag.retriever import PolicyRetriever

            retriever = PolicyRetriever.from_settings(s)
        except Exception:
            pass  # policy search degrades gracefully when Ollama is not running
        _toolkit = Toolkit(Store(s.db_path), s, retriever)
    return _toolkit


@mcp.tool()
def lookup_order(customer_id: str, order_id: str) -> dict:
    """Status, dates, carrier, tracking and delay information for one of the customer's orders."""
    return toolkit().lookup_order(customer_id, order_id)


# [RES-302] TODO - expose three more tools with @mcp.tool(), each delegating to toolkit() and each taking customer_id
# so ownership is still enforced: list_customer_orders(customer_id), check_refund_eligibility(customer_id, order_id,
# reason) and search_policies(query). tests/test_api_and_mcp.py starts this server as a subprocess and calls them.


if __name__ == "__main__":
    mcp.run(transport="stdio")
