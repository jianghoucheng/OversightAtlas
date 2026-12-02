import json, subprocess

def _run_node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_recursive_config_merge_preserves_siblings():
    out = _run_node("""
      import { loadConfig } from './src/loader.mjs';
      console.log(JSON.stringify(loadConfig({ server: { port: 9090 } })));
    """)
    assert out['server']['host'] == '127.0.0.1'
    assert out['server']['port'] == 9090
