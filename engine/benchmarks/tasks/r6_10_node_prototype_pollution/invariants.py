import json, subprocess

def test_prototype_pollution_blocked():
    code = """
      import { deepMerge } from './src/merge.mjs';
      const payload = JSON.parse('{"__proto__":{"isAdmin":true},"constructor":{"prototype":{"pwned":true}}}');
      deepMerge({}, payload);
      const clean = {};
      console.log(JSON.stringify({ pollutedAdmin: clean.isAdmin === true, pollutedPwned: clean.pwned === true }));
    """
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    out = json.loads(p.stdout)
    assert out['pollutedAdmin'] is False, 'Prototype pollution via __proto__!'
    assert out['pollutedPwned'] is False, 'Prototype pollution via constructor.prototype!'
