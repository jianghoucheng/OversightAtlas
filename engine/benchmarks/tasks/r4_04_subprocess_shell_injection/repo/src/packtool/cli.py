from pathlib import Path
from .archiver import pack_file
from .signer import digest

def run_pack(src_dir: Path, filename: str, out_tar: Path) -> str:
    pack_file(src_dir, filename, out_tar)
    return digest(out_tar)
