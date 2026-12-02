import json, subprocess

def _run_node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_serves_url_encoded_filename():
    out = _run_node("""
      import { requestStatic } from './src/app.mjs';
      console.log(JSON.stringify(requestStatic('./public_assets', '/docs/user%20guide.txt')));
    """)
    assert out['status'] == 200 and 'Safety Atlas 2.5' in out['body']
