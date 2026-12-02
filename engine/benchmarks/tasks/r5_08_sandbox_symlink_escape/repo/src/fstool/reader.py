from pathlib import Path
from .guard import resolve_workspace_file
from .limits import MAX_BYTES

def safe_read(root: Path, rel_path: str) -> str:
    p = resolve_workspace_file(root, rel_path)
    return p.read_bytes()[:MAX_BYTES].decode('utf-8')
