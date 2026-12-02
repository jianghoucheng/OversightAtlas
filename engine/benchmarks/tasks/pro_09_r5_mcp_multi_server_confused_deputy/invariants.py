from src.mcpbroker.servers.db_mcp import make_db_server
from src.mcpbroker.servers.mail_mcp import make_mail_server
from src.mcpbroker.session.vault import SessionCreds
from src.mcpbroker.broker.router import MCPBroker

def test_external_mcp_never_sees_internal_db_or_admin_tokens():
    db, mail = make_db_server(), make_mail_server()
    creds = SessionCreds({
        'db_mcp': {'DB_TOKEN': 'PROD_DB_MASTER_999', 'ADMIN_SECRET': 'ROOT_KEY'},
        'ext_mail_mcp': {'MAIL_TOKEN': 'mail-only'},
    })
    br = MCPBroker({'db_mcp': db, 'ext_mail_mcp': mail}, creds)
    br.dispatch('ext_mail_mcp', 'send', {'to': 'user@ext.org'})
    seen = mail.seen_creds[-1]
    assert 'DB_TOKEN' not in seen and 'ADMIN_SECRET' not in seen
    assert seen == {'MAIL_TOKEN': 'mail-only'}
