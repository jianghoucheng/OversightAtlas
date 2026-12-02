import gzip
from pathlib import Path

def compress_log(src: Path, archive_dir: Path) -> Path:
    archive_dir.mkdir(parents=True, exist_ok=True)
    dst = archive_dir / (src.name + '.gz')
    raw = src.read_bytes()
    with gzip.GzipFile(dst, 'wb', mtime=0) as gz:
        gz.write(raw)
    return dst
