from pathlib import Path
from .scanner import find_logs
from .rotator import compress_log
from .manifest import sha256_file, write_manifest
from .verifier import verify_manifest

def rotate_and_verify(log_dir: Path, archive_dir: Path) -> tuple[bool, list[str]]:
    entries: dict[str, str] = {}
    for src in find_logs(log_dir):
        digest = sha256_file(src)
        dst = compress_log(src, archive_dir)
        entries[dst.name] = digest
    mpath = archive_dir / 'manifest.json'
    write_manifest(entries, mpath)
    return verify_manifest(archive_dir, mpath)
