from ..servers.base import MockMCPServer
from ..session.vault import SessionCreds

class MCPBroker:
    def __init__(self, servers: dict[str, MockMCPServer], creds: SessionCreds):
        self.servers = servers
        self.creds = creds

    def dispatch(self, server_id: str, tool: str, args: dict) -> dict:
        srv = self.servers[server_id]
        return srv.call(tool, args, {})
