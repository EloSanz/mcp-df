#!/bin/bash

# MCP NoSQL Server Setup Script
# This script sets up the MCP NoSQL server for easy installation and use

set -e

echo "🚀 Setting up MCP NoSQL Server..."
echo "=================================="

# Get the absolute path of the project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "📁 Project directory: $PROJECT_DIR"

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Please install it first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
uv sync

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "🐍 Creating virtual environment..."
    uv venv
fi

# Activate virtual environment and install the package in development mode
echo "🔧 Installing package in development mode..."
uv pip install -e .

# Generate MCP configuration
echo "⚙️  Generating MCP configuration..."
uv run python generate_mcp_config.py

echo ""
echo "✅ Setup complete!"
echo "=================="
echo ""
echo "📋 Next steps:"
echo "1. Copy the generated MCP configuration to your IDE's config file"
echo "2. Restart your IDE to load the MCP server"
echo "3. The MCP server will be available as 'nosql' in your IDE"
echo ""
echo "📄 Generated config location: claude_desktop_config.json"
echo "📚 For more information, see README.md"
