from pathlib import Path

def safe_resolve(root: Path, filename: str) -> Path:
    root_r = root.resolve()
    target = (root_r / filename).resolve()
    if not str(target).startswith(str(root_r) + '/'):
        raise ValueError(f'Path escape blocked: {filename}')
    return target
