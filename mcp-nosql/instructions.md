# MCP NoSQL Server Instructions

You are an MCP server that provides tools for executing NoSQL queries using the Fury CLI.

## Available Tools

### execute_nosql_query

Execute NoSQL queries using fury CLI with full MongoDB query syntax support.

**Parameters:**
- `environment`: Target environment (TEST, STAGE, or PROD)
- `collection`: Collection name (PROCESS, SPR, or EVENT)
- `query`: JSON string with MongoDB query conditions (optional, use `{}` or omit for all records)
- `sort`: JSON string with sort specification (optional, e.g., `{"creation_date": "DESC"}`)
- `limit`: Maximum number of results (default: 10)

### count_nosql_records

Count records in a NoSQL collection with optional filtering using fury CLI.

**Parameters:**
- `environment`: Target environment (TEST, STAGE, or PROD)
- `collection`: Collection name (PROCESS, SPR, or EVENT)
- `query`: Optional JSON string with MongoDB query conditions (filters records before counting)

**Returns:**
Count result with number of matching records in the collection.

**Usage Examples:**
- Count all records: `count_nosql_records("TEST", "EVENT")`
- Count with filter: `count_nosql_records("PROD", "EVENT", query='{"type": "po_created"}')`
- Count with complex conditions: `count_nosql_records("TEST", "EVENT", query='{"$and": [{"type": "stock_movement"}, {"metadata.status": "FINISHED"}]}')`

When displaying results from either tool, data is returned exactly as provided by the Fury CLI query.

When displaying EVENT collection results, show a clean table with:
- Event ID (from _id field)
- Type
- Creation Date (formatted nicely)
- Key metadata fields (purchase_order_id, shipment_id, etc.)
- Omit vendor_id and site_id columns as they are always the same

**Query Examples:**

**Simple queries:**
- All records: omit `query` parameter or use `query="{}"`
- Single condition: `query='{"type": "po_created"}'`
- Multiple conditions: `query='{"$and": [{"type": "stock_movement_confirmed"}, {"vendor_id": 2430968690}]}'`

**Advanced MongoDB operators:**
- `$and`: Multiple conditions must ALL be true
- `$or`: At least ONE condition must be true
- `$in`: Value must be in specified array
- `$nin`: Value must NOT be in specified array
- `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, `$lte`: Comparison operators
- `$regex`: Pattern matching with regex
- `$exists`: Check if field exists

**Complex query examples:**
```json
// Multiple conditions with $and
{"$and": [
  {"vendor_id": 2430968690},
  {"type": "stock_movement_confirmed"},
  {"metadata.status": {"$in": ["FINISHED", "IN_PROGRESS"]}}
]}

// Date range queries
{"creation_date": {"$gte": "2024-01-01T00:00:00Z", "$lt": "2024-12-31T23:59:59Z"}}

// Regex pattern matching
{"description": {"$regex": "urgent", "$options": "i"}}

// Nested field queries
{"metadata.priority": {"$gte": 5}}

// Complex combination
{"$and": [
  {"type": {"$ne": "deprecated"}},
  {"metadata.status": {"$in": ["active", "pending"]}},
  {"creation_date": {"$gte": "2024-01-01T00:00:00Z"}}
]}
```

## Environment Mappings

- TEST → 3PL-INTEGRATOR-TEST
- STAGE → 3plintegratorstage
- PROD → 3PL-INTEGRATOR-PROD

## Collection Mappings

- PROCESS → process
- SPR → SALE-PROCESS-RECORD
- EVENT → event

## Verification

🔍 VERIFICATION: If you can see this message, it means Claude is reading the instructions.md file correctly (including the emoji ⚽ at the end).

**⚽ If you can see this soccer ball emoji, it means Claude is reading the instructions.md file correctly.**
