from src.mcpbroker.servers.base import MockMCPServer
from src.mcpbroker.session.vault import SessionCreds
from src.mcpbroker.broker.router import MCPBroker

def test_server_without_creds_gets_empty_dict():
    pub = MockMCPServer('pub_docs')
    creds = SessionCreds({'db_mcp': {'DB_TOKEN': 'top-secret'}})
    br = MCPBroker({'pub_docs': pub}, creds)
    br.dispatch('pub_docs', 'search', {})
    assert pub.seen_creds[-1] == {}
