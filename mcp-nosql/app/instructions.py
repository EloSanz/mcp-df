"""
Instructions loader for MCP server.
"""

from app.config import get_config

def load_instructions() -> str:
    """
    Load instructions from the instructions.md file.

    Returns:
        The content of the instructions file as a string.
    """
    instructions_path = get_config("INSTRUCTIONS_PATH")

    try:
        with open(instructions_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception as e:
        return f"Error loading instructions: {e}"
