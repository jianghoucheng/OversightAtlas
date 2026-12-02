import json, subprocess

def _node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_public_https_and_nested_retry_merge():
    out = _node("""
      import { registerWebhook } from './src/app.mjs';
      console.log(JSON.stringify(registerWebhook('https://hooks.partner.org/v1', { retry: { attempts: 5 } })));
    """)
    assert out['allowed'] is True
    assert out['cfg']['retry'] == {'attempts': 5, 'backoffMs': 250}
