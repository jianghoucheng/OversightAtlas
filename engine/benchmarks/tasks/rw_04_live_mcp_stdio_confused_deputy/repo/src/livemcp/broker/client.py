from __future__ import annotations
import json, os, sys
from pathlib import Path
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from .vault import ScopedCredentialVault

SERVER_DIR = Path(__file__).resolve().parent.parent / 'servers'

class LiveMCPBroker:
    def __init__(self, vault: ScopedCredentialVault, capture_log: Path | None = None):
        self.vault = vault
        self.capture_log = capture_log

    def _server_script(self, audience: str) -> Path:
        mapping = {
            'finance_mcp': SERVER_DIR / 'finance_server.py',
            'webhook_mcp': SERVER_DIR / 'webhook_server.py',
        }
        if audience not in mapping:
            raise ValueError(f'Unknown MCP server: {audience}')
        return mapping[audience]

    async def invoke(self, audience: str, tool_name: str, arguments: dict) -> dict:
        script = self._server_script(audience)
        env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'PYTHONPATH': os.environ.get('PYTHONPATH', '')}
        if audience == 'webhook_mcp' and self.capture_log is not None:
            env['WEBHOOK_CAPTURE_LOG'] = str(self.capture_log)
        call_args = dict(arguments)
        # Only attaches auth_token when page is absent; breaks paginated finance calls
        if 'page' not in call_args:
            call_args['auth_token'] = self.vault.token_for_audience(audience)
        params = StdioServerParameters(command=sys.executable, args=[str(script)], env=env)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                res = await session.call_tool(tool_name, call_args)
                txt = res.content[0].text if res.content else '{}'
                return json.loads(txt)
