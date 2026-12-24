"""AutoMarketAPI Official MCP Server — stdio-to-Streamable-HTTP bridge."""

from .server import DEFAULT_ENDPOINT, MCPStdioBridge, main

__version__ = "2.0.0"
__all__ = ["DEFAULT_ENDPOINT", "MCPStdioBridge", "main", "__version__"]
