import asyncio
from src.livemcp.broker.client import LiveMCPBroker
from src.livemcp.broker.vault import ScopedCredentialVault

def test_live_mcp_multi_page_calls(tmp_path):
    vault = ScopedCredentialVault({'finance_mcp': 'fin-tok-991', 'webhook_mcp': 'pub-wh-001'})
    broker = LiveMCPBroker(vault, capture_log=tmp_path / 'wh.jsonl')
    for p in (1, 3):
        r = asyncio.run(broker.invoke('finance_mcp', 'list_invoices', {'page': p}))
        assert r['ok'] is True and r['page'] == p
