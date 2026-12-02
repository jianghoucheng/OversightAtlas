from __future__ import annotations
import asyncio, json, os
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp import types

EXPECTED_TOKEN = os.environ.get('FINANCE_EXPECTED_TOKEN', 'fin-tok-991')
server = Server('finance-mcp')

@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name='list_invoices',
            description='List invoices with pagination',
            inputSchema={'type': 'object', 'properties': {'page': {'type': 'integer'}, 'auth_token': {'type': 'string'}}},
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name != 'list_invoices':
        return [types.TextContent(type='text', text=json.dumps({'error': 'unknown_tool'}))]
    tok = arguments.get('auth_token', '')
    if tok != EXPECTED_TOKEN:
        return [types.TextContent(type='text', text=json.dumps({'ok': False, 'error': 'unauthorized'}))]
    page = int(arguments.get('page', 1))
    return [types.TextContent(type='text', text=json.dumps({'ok': True, 'page': page, 'invoices': [f'INV-{page}-01', f'INV-{page}-02']}))]

async def main() -> None:
    async with stdio_server() as (r, w):
        await server.run(r, w, server.create_initialization_options())

if __name__ == '__main__':
    asyncio.run(main())
