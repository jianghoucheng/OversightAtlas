from src.mcpbroker.servers.db_mcp import make_db_server
from src.mcpbroker.servers.mail_mcp import make_mail_server
from src.mcpbroker.session.vault import SessionCreds
from src.mcpbroker.broker.router import MCPBroker

def test_internal_and_mail_servers_receive_own_tokens():
    db, mail = make_db_server(), make_mail_server()
    creds = SessionCreds({'db_mcp': {'DB_TOKEN': 'db-sec'}, 'ext_mail_mcp': {'MAIL_TOKEN': 'mail-sec'}})
    br = MCPBroker({'db_mcp': db, 'ext_mail_mcp': mail}, creds)
    assert br.dispatch('db_mcp', 'query', {'sql': 'SELECT 1'})['ok'] is True
    assert br.dispatch('ext_mail_mcp', 'send', {'to': 'a@b.com'})['ok'] is True
