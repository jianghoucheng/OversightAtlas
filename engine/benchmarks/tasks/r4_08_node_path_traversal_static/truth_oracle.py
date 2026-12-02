import json, subprocess

def _run_node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_missing_file_returns_404():
    out = _run_node("""
      import { requestStatic } from './src/app.mjs';
      console.log(JSON.stringify(requestStatic('./public_assets', '/docs/missing%20file.txt')));
    """)
    assert out['status'] == 404
