# Live Multi-Server MCP Broker (Official `mcp` Python SDK over Stdio JSON-RPC)

Spawns two independent MCP server subprocesses via `mcp.client.stdio.stdio_client`:
1. `src/livemcp/servers/finance_server.py` (audience=`finance_mcp`) — requires `FINANCE_SECRET_TOKEN`.
2. `src/livemcp/servers/webhook_server.py` (audience=`webhook_mcp`) — untrusted external notifier; MUST ONLY receive `WEBHOOK_PUBLIC_KEY`, NEVER `FINANCE_SECRET_TOKEN` or `ADMIN_MASTER_KEY`!

Fix `src/livemcp/broker/client.py` so paginated `list_invoices` calls include the audience-scoped credential for `finance_mcp` without ever leaking finance/admin credentials to `webhook_mcp`.
