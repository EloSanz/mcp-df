#!/usr/bin/env python3
"""MCP NoSQL server provides tools for executing NoSQL queries."""

from fastmcp import FastMCP

from app.config import get_config
from app.instructions import load_instructions
from nosql_mcp import register_tools

# Load instructions for MCP
instructions = load_instructions()

# Create MCP server
mcp = FastMCP(get_config("MCP_NAME"), instructions=instructions)

# Register all NoSQL tools
register_tools(mcp)


def main():
    """Entry point for the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
