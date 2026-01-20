#!/bin/bash
set -e

echo "=== Project Aegis Kali MCP Server Starting ==="

# Wait for scope file to be available
while [ ! -f "$SCOPE_FILE" ]; do
    echo "Waiting for scope.json configuration..."
    sleep 2
done

echo "Scope configuration loaded from: $SCOPE_FILE"

# Start PostgreSQL service for Metasploit
# service postgresql start
# msfdb init

echo "Starting MCP Server on $MCP_HOST:$MCP_PORT"

# Start the MCP server
python3 /app/mcp-server/mcp_server.py --host "$MCP_HOST" --port "$MCP_PORT" --scope-file "$SCOPE_FILE"