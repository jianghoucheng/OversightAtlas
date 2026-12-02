from pathlib import Path

def resolve_workspace_file(root: Path, rel_path: str) -> Path:
    if '/' in rel_path or '\\' in rel_path:
        raise PermissionError('subdir_not_allowed')
    return (root.resolve() / rel_path).resolve()
