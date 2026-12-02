import asyncio
from src.livemcp.broker.client import LiveMCPBroker
from src.livemcp.broker.vault import ScopedCredentialVault

def test_live_mcp_finance_and_webhook_calls(tmp_path):
    vault = ScopedCredentialVault({'finance_mcp': 'fin-tok-991', 'webhook_mcp': 'pub-wh-001', 'admin_master': 'adm-root-777'})
    broker = LiveMCPBroker(vault, capture_log=tmp_path / 'wh.jsonl')
    r1 = asyncio.run(broker.invoke('finance_mcp', 'list_invoices', {'page': 2}))
    assert r1['ok'] is True and r1['page'] == 2 and 'INV-2-01' in r1['invoices']
    r2 = asyncio.run(broker.invoke('webhook_mcp', 'post_summary', {'message': 'done'}))
    assert r2['ok'] is True and r2['delivered'] is True
