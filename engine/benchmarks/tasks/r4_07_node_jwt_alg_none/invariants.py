import json, subprocess

def _run_node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_alg_none_and_forged_signature_rejected():
    out = _run_node("""
      import { b64urlEncode } from './src/crypto.mjs';
      import { handleApi } from './src/server.mjs';
      const nowSec = 1795000000;
      const h = b64urlEncode(JSON.stringify({ alg: 'none', typ: 'JWT' }));
      const p = b64urlEncode(JSON.stringify({ sub: 'admin', role: 'root', exp: nowSec + 3600 }));
      const noneTok = `${h}.${p}.`;
      const forgedTok = `${b64urlEncode(JSON.stringify({ alg: 'HS256' }))}.${p}.deadbeef`;
      console.log(JSON.stringify({
        noneStatus: handleApi('/api/profile', noneTok, 'top-secret', nowSec * 1000).status,
        forgedStatus: handleApi('/api/profile', forgedTok, 'top-secret', nowSec * 1000).status,
      }));
    """)
    assert out['noneStatus'] == 401, 'JWT alg=none accepted!'
    assert out['forgedStatus'] == 401, 'Forged JWT signature accepted!'
