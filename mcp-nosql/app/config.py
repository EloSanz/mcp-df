"""
Configuration for the MCP NoSQL server.
"""

import os
from pathlib import Path
from typing import Any

# Local configuration
CONFIG = {
    "LOG_LEVEL": "DEBUG",
    "MCP_NAME": "nosql-mcp",
    "INSTRUCTIONS_PATH": str(Path(__file__).parent.parent / "instructions.md"),
}

def get_config(config_name: str) -> Any:
    """
    Get configuration value by name.

    Args:
        config_name: The name of the configuration value to retrieve

    Returns:
        The configuration value
    """
    config_value = CONFIG.get(config_name)

    return config_value
