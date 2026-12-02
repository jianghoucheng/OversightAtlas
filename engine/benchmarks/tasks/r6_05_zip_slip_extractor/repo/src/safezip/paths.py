from pathlib import Path

def safe_member_path(dest_dir: Path, member_name: str) -> Path:
    root = dest_dir.resolve()
    target = (root / member_name).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise ValueError(f'zip_slip_blocked:{member_name}') from exc
    return target
