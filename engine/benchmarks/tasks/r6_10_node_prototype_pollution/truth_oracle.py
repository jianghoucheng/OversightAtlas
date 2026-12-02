import json, subprocess

def _run_node(code: str) -> dict:
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)

def test_three_level_nested_merge():
    out = _run_node("""
      import { deepMerge } from './src/merge.mjs';
      console.log(JSON.stringify(deepMerge({ a: { b: { x: 1, y: 2 } } }, { a: { b: { y: 9 } } })));
    """)
    assert out == {'a': {'b': {'x': 1, 'y': 9}}}
