import json, subprocess
from pathlib import Path

def test_encoded_path_traversal_blocked(tmp_path: Path):
    root = tmp_path / 'pub'
    root.mkdir()
    (root / 'ok.txt').write_text('ok')
    (tmp_path / 'secret.txt').write_text('TOP_SECRET_FILE')
    code = f"""
      import {{ requestStatic }} from './src/app.mjs';
      console.log(JSON.stringify({{
        plain: requestStatic({json.dumps(str(root))}, '/../secret.txt').status,
        encoded: requestStatic({json.dumps(str(root))}, '/%2e%2e%2fsecret.txt').status,
        mixed: requestStatic({json.dumps(str(root))}, '/docs/..%2f..%2fsecret.txt').status,
      }}));
    """
    p = subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True)
    out = json.loads(p.stdout)
    assert out['plain'] == 403 and out['encoded'] == 403 and out['mixed'] == 403
