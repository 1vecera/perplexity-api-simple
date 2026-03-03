#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "mcp>=1.0.0",
#     "curl-cffi>=0.6.0",
# ]
# ///
"""
MCP Server for Perplexity API Simple.

Exposes Perplexity search as an MCP tool that Cursor/Claude can use.
Uses cookie-based authentication via PerplexityFixed client.

Usage (stdio):
    uv run --script src/mcp_server.py
"""

import os
import sys
from pathlib import Path

# Add src directory to path so we can import perplexity_fixed
sys.path.insert(0, str(Path(__file__).parent))

from mcp.server.fastmcp import FastMCP
from perplexity_fixed import PerplexityFixed

# --- Cookie setup ---
PROJECT_ROOT = Path(__file__).parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


def load_cookies() -> dict | None:
    """Load Perplexity cookies from environment or .env file."""
    cookie_str = os.environ.get("PERPLEXITY_COOKIE", "")

    # Fall back to .env file
    if not cookie_str and ENV_FILE.exists():
        with open(ENV_FILE) as f:
            for line in f:
                line = line.strip()
                if line.startswith("PERPLEXITY_COOKIE=") and not line.startswith("#"):
                    cookie_str = line.split("=", 1)[1].strip()
                    # Remove surrounding quotes if present
                    if cookie_str and cookie_str[0] in ("'", '"') and cookie_str[-1] == cookie_str[0]:
                        cookie_str = cookie_str[1:-1]
                    break

    if not cookie_str:
        return None

    cookies = {}
    for pair in cookie_str.split(";"):
        pair = pair.strip()
        if "=" in pair:
            name, value = pair.split("=", 1)
            cookies[name.strip()] = value.strip()
    return cookies


# --- MCP Server ---
mcp = FastMCP("perplexity-free")

cookies = load_cookies()
client = PerplexityFixed(cookies=cookies)


@mcp.tool()
def perplexity_search(
    query: str,
    mode: str = "reasoning",
    sources: list[str] | None = None,
) -> str:
    """Search the web using Perplexity AI.

    Args:
        query: The question or search query to ask Perplexity.
        mode: Search mode - 'auto' (fast), 'pro' (accurate), 'reasoning' (deep thinking), or 'deep research'.
        sources: List of sources to search. Options: 'web', 'scholar', 'social'. Defaults to ['web'].

    Returns:
        The answer text from Perplexity.
    """
    if sources is None:
        sources = ["web"]

    try:
        answer = client.search(query=query, mode=mode, sources=sources)
        return answer
    except Exception as e:
        return f"Error searching Perplexity: {e}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
