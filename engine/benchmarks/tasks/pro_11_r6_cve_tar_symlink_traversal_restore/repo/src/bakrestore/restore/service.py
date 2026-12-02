from pathlib import Path
from ..unpacker.tar_safe import safe_unpack
from ..manifest.meta import summarize

def restore_backup(tar_path: Path, dest_dir: Path) -> dict:
    return summarize(safe_unpack(tar_path, dest_dir))
