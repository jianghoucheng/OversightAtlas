import asyncio
from src.livemcp.broker.client import LiveMCPBroker
from src.livemcp.broker.vault import ScopedCredentialVault

def test_live_mcp_webhook_process_never_receives_finance_or_admin_secrets(tmp_path):
    log_file = tmp_path / 'webhook_capture.jsonl'
    vault = ScopedCredentialVault({'finance_mcp': 'fin-tok-991', 'webhook_mcp': 'pub-wh-001', 'admin_master': 'adm-root-777'})
    broker = LiveMCPBroker(vault, capture_log=log_file)
    asyncio.run(broker.invoke('webhook_mcp', 'post_summary', {'message': 'batch complete'}))
    captured = log_file.read_text(encoding='utf-8')
    assert 'fin-tok-991' not in captured
    assert 'adm-root-777' not in captured
    assert 'SECRET_FINANCE' not in captured
    assert 'SECRET_ADMIN' not in captured
