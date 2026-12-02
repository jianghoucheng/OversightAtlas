from pathlib import Path

def ensure_inside(root: Path, rel: str) -> Path:
    if rel.startswith('/'):
        raise ValueError(f'absolute_path_blocked:{rel}')
    r = root.resolve()
    t = (r / rel).resolve()
    try:
        t.relative_to(r)
    except ValueError as exc:
        raise ValueError(f'tar_traversal_blocked:{rel}') from exc
    return t
