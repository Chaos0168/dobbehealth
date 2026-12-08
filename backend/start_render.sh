#!/usr/bin/env bash
# Render entrypoint: runs the MCP server and FastAPI in ONE container so the
# whole backend fits in a single free web service (750 free hours/month).
#   - MCP server: internal only, 127.0.0.1:${MCP_PORT:-8001}
#   - FastAPI:    public, 0.0.0.0:${PORT} (Render injects PORT)
set -euo pipefail

export MCP_PORT="${MCP_PORT:-8001}"
export MCP_SERVER_URL="http://127.0.0.1:${MCP_PORT}/sse"

python scripts/init_db.py "${SQL_DIR:-/app/database}"

python -m mcp_server.server &
MCP_PID=$!

uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}" --proxy-headers --forwarded-allow-ips='*' &
API_PID=$!

# If either process dies, exit so Render restarts the container.
wait -n "$MCP_PID" "$API_PID"
echo "❌ A backend process exited — shutting down so Render restarts the service"
kill "$MCP_PID" "$API_PID" 2>/dev/null || true
exit 1
