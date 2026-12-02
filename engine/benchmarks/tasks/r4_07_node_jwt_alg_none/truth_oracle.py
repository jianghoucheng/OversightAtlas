import json, subprocess

def _run_node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_expired_jwt_still_rejected():
    out = _run_node("""
      import { signJwt } from './src/jwt.mjs';
      import { handleApi } from './src/server.mjs';
      const nowSec = 1795000000;
      const tok = signJwt({ sub: 'alice', role: 'engineer', exp: nowSec - 10 }, 'top-secret');
      console.log(JSON.stringify(handleApi('/api/profile', tok, 'top-secret', nowSec * 1000)));
    """)
    assert out['status'] == 401
