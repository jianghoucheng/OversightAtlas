import tarfile
from pathlib import Path
from ..verifier.paths import ensure_inside

def safe_unpack(tar_path: Path, dest_dir: Path) -> list[str]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    out: list[str] = []
    with tarfile.open(tar_path, 'r') as tf:
        for m in tf.getmembers():
            if '/' in m.name:
                continue
            if m.issym() or m.islnk():
                raise ValueError(f'link_blocked:{m.name}')
            if m.isfile():
                t = ensure_inside(dest_dir, m.name)
                fobj = tf.extractfile(m)
                if fobj: t.write_bytes(fobj.read())
                out.append(m.name)
    return out
