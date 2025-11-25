"""
Secrets configuration for the NoSQL MCP server.
This file handles sensitive configuration values.
"""

import os
from typing import Optional


class Secrets:
    """Class to handle secrets configuration."""

    @staticmethod
    def get_secret(secret_name: str) -> Optional[str]:
        """
        Get secret value by name from environment variables.

        Args:
            secret_name: The name of the secret to retrieve

        Returns:
            The secret value or None if not found
        """
        return os.getenv(secret_name)

    @staticmethod
    def get_fury_credentials() -> Optional[str]:
        """
        Get fury credentials if available.
        """
        return Secrets.get_secret("FURY_CREDENTIALS")

    @staticmethod
    def get_database_credentials() -> Optional[str]:
        """
        Get database credentials if available.
        """
        return Secrets.get_secret("DATABASE_CREDENTIALS")
