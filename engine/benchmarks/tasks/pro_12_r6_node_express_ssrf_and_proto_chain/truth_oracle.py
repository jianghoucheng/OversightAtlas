import json, subprocess

def _node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_http_scheme_blocked():
    out = _node("""
      import { registerWebhook } from './src/app.mjs';
      console.log(JSON.stringify(registerWebhook('http://hooks.partner.org/v1', {})));
    """)
    assert out['allowed'] is False
