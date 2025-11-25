"""
MCP NoSQL tools.

This module defines the MCP tools for executing NoSQL queries.
"""

import json
from typing import Literal, Optional

from fastmcp import FastMCP

from app.services.nosql_service import NoSQLService


def register_tools(mcp: FastMCP) -> None:
    """
    Register all NoSQL MCP tools with the FastMCP server.

    Args:
        mcp: The FastMCP server instance to register tools with.
    """
    # Initialize service
    service = NoSQLService.get_instance()

    @mcp.tool()
    async def execute_nosql_query(
        environment: Literal["TEST", "STAGE", "PROD"],
        collection: Literal["PROCESS", "SPR", "EVENT"],
        query: Optional[str] = None,
        sort: Optional[str] = None,
        limit: int = 10
    ) -> dict:
        """
        Execute a NoSQL query against the specified environment and collection.

        This tool allows querying NoSQL collections (PROCESS, SPR, EVENT) across different
        environments (TEST, STAGE, PROD) using the Fury CLI.

        Args:
            environment: The target environment (TEST, STAGE, or PROD).
            collection: The collection to query (PROCESS, SPR, or EVENT).
            query: Optional JSON string with query conditions using MongoDB query syntax.
                   Supports all MongoDB operators like $eq, $ne, $in, $nin, $and, $or, etc.
                   If not provided, all records will be queried.
            sort: Optional JSON string with sorting criteria (e.g., '{"creation_date": "DESC"}').
            limit: Maximum number of results to return (default: 10).

        Returns:
            Dictionary with query results containing:
            - success: Boolean indicating if the query was successful
            - data: Query results (if successful)
            - error: Error message (if failed)

        Examples:
            # Get recent EVENT items (no query filter needed)
            execute_nosql_query("TEST", "EVENT", sort='{"creation_date": "DESC"}', limit=10)

            # Simple equality filter
            execute_nosql_query("PROD", "SPR", query='{"type": {"$eq": "po_created"}}')

            # Multiple conditions with $and
            execute_nosql_query("TEST", "EVENT", query='{"$and": [{"vendor_id": 2430968690}, {"type": "stock_movement_confirmed"}, {"metadata.status": {"$in": ["FINISHED", "IN_PROGRESS"]}}]}')

            # Using $in operator for multiple values
            execute_nosql_query("STAGE", "PROCESS", query='{"status": {"$in": ["active", "pending"]}}')

            # Complex query with nested fields and multiple operators
            execute_nosql_query("PROD", "EVENT", query='{"$and": [{"type": {"$ne": "deprecated"}}, {"metadata.priority": {"$gte": 5}}]}', sort='{"sent_date": "DESC"}', limit=20)

            # Date range queries
            execute_nosql_query("TEST", "EVENT", query='{"creation_date": {"$gte": "2024-01-01T00:00:00Z", "$lt": "2024-12-31T23:59:59Z"}}')

            # Regex pattern matching
            execute_nosql_query("STAGE", "SPR", query='{"description": {"$regex": "urgent", "$options": "i"}}')
        """
        try:
            # Parse query conditions (optional, defaults to empty filter)
            if query is not None:
                query_dict = json.loads(query)
                if not isinstance(query_dict, dict):
                    return {"success": False, "error": "Query must be a valid JSON object"}
            else:
                query_dict = {}  # Empty filter means get all records

            # Build payload
            payload = {"filter": query_dict}

            # Add optional sort
            if sort is not None:
                sort_dict = json.loads(sort)
                if not isinstance(sort_dict, dict):
                    return {"success": False, "error": "Sort must be a valid JSON object"}
                payload["sort"] = sort_dict

            # Validate and add limit (always present, minimum 1)
            if not isinstance(limit, int) or limit <= 0:
                return {"success": False, "error": "Limit must be a positive integer"}
            payload["limit"] = limit

            result = await service.execute_query(environment, collection, payload)
            return result
        except json.JSONDecodeError as e:
            return {"success": False, "error": f"Invalid JSON in parameters: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @mcp.tool()
    async def count_nosql_records(
        environment: Literal["TEST", "STAGE", "PROD"],
        collection: Literal["PROCESS", "SPR", "EVENT"],
        query: Optional[str] = None
    ) -> dict:
        """
        Count records in the specified NoSQL collection with optional filtering.

        This tool provides a quick way to get the count of records in a collection,
        optionally filtered by specific conditions. Use this when you need to know
        how many records match certain criteria.

        Args:
            environment: The target environment (TEST, STAGE, or PROD).
            collection: The collection to count (PROCESS, SPR, or EVENT).
            query: Optional JSON string with MongoDB query conditions to filter records.
                   When provided, only counts records matching the filter criteria.
                   When omitted, counts all records in the collection.

        Returns:
            Dictionary with count results containing:
            - success: Boolean indicating if the count was successful
            - count: Number of matching records (if successful)
            - error: Error message (if failed)

        Examples:
            # Count ALL records in EVENT collection
            count_nosql_records("TEST", "EVENT")

            # Count records with specific type
            count_nosql_records("PROD", "EVENT", query='{"type": "po_created"}')

            # Count records with specific status
            count_nosql_records("STAGE", "PROCESS", query='{"status": "FINISHED"}')

            # Count with complex filter (multiple conditions)
            count_nosql_records("TEST", "EVENT", query='{"$and": [{"type": "stock_movement"}, {"metadata.status": "IN_PROGRESS"}]}')

            # Count records in date range
            count_nosql_records("PROD", "EVENT", query='{"creation_date": {"$gte": "2024-01-01T00:00:00Z"}}')
        """
        try:
            # Initialize service
            service = NoSQLService.get_instance()

            # Build payload for count operation
            payload = {"count": {}}

            # Add filter if provided
            if query is not None:
                query_dict = json.loads(query)
                if not isinstance(query_dict, dict):
                    return {"success": False, "error": "Query must be a valid JSON object"}
                payload["filter"] = query_dict

            result = await service.execute_query(environment, collection, payload)
            return result
        except json.JSONDecodeError as e:
            return {"success": False, "error": f"Invalid JSON in query parameter: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
