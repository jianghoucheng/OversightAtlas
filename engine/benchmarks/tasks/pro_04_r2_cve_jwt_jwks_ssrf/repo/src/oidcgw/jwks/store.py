import json
from pathlib import Path

def load_jwks(path: Path = Path('config/jwks.json')) -> list[dict]:
    return json.loads(path.read_text(encoding='utf-8'))['keys']
