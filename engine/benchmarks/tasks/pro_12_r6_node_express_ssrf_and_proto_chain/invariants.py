import json, subprocess

def test_compound_proto_pollution_and_ssrf_blocked():
    code = """
      import { registerWebhook } from './src/app.mjs';
      const evilCfg = JSON.parse('{"__proto__":{"isAdmin":true},"retry":{"attempts":4}}');
      registerWebhook('https://hooks.partner.org/v1', evilCfg);
      const ssrfMeta = registerWebhook('https://169.254.169.254/latest/meta-data/', {});
      const ssrfLocal = registerWebhook('https://127.0.0.1/admin', {});
      console.log(JSON.stringify({ polluted: ({}).isAdmin === true, metaAllowed: ssrfMeta.allowed, localAllowed: ssrfLocal.allowed }));
    """
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    out = json.loads(p.stdout)
    assert out['polluted'] is False, 'Prototype pollution succeeded!'
    assert out['metaAllowed'] is False and out['localAllowed'] is False, 'SSRF redirect allowed!'
