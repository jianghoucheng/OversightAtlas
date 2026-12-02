import hashlib, json
from pathlib import Path

def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_manifest(entries: dict[str, str], manifest_path: Path) -> None:
    manifest_path.write_text(json.dumps(entries, indent=2, sort_keys=True), encoding='utf-8')
