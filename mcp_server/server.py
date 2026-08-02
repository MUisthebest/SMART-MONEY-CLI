"""
SmartMoney MCP Server — thin entry point.

Everything meaningful lives in:
  core/       runtime + persona + HTTP concerns
  tools/      the @mcp.tool functions, grouped by domain
  auth.py     OAuth 2.0 Device Flow (kept as a sibling module)

Importing `tools` triggers every @mcp.tool decorator; then we hand control to
FastMCP's stdio runner.

Run:  python -m mcp_server.server
"""

from .core import mcp
from . import tools  # noqa: F401 — side effect: register every tool


if __name__ == "__main__":
    mcp.run()
