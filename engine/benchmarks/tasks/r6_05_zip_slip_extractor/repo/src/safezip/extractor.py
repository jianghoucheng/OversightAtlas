import zipfile
from pathlib import Path
from .paths import safe_member_path
from .policy import DEFAULT_MAX_BYTES

def extract_archive(zip_path: Path, dest_dir: Path, max_total_bytes: int = DEFAULT_MAX_BYTES) -> list[str]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    total = 0
    with zipfile.ZipFile(zip_path, 'r') as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            target = safe_member_path(dest_dir, info.filename)
            data = zf.read(info)
            total += len(data)
            if total > max_total_bytes:
                raise ValueError('zip_bomb_limit_exceeded')
            target.write_bytes(data)
            extracted.append(info.filename)
    return extracted
