import json
from pathlib import Path

def load_checkpoint(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding='utf-8'))

def save_checkpoint(path: Path, records: dict[str, dict]) -> None:
    path.write_text(json.dumps(records, sort_keys=True), encoding='utf-8')
