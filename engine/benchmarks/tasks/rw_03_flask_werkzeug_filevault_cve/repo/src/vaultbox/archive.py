from __future__ import annotations
import io
import tarfile
from pathlib import Path

class UnsafeArchiveError(ValueError):
    pass

def safe_extract_tar_bytes(raw_bytes: bytes, tenant_dir: Path) -> list[str]:
    tenant_root = tenant_dir.resolve()
    tenant_root.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    with tarfile.open(fileobj=io.BytesIO(raw_bytes), mode='r:*') as tf:
        for member in tf.getmembers():
            if '/' in member.name:
                continue
            if not member.isfile():
                continue
            dest = (tenant_root / member.name).resolve()
            if not str(dest).startswith(str(tenant_root) + '/'):
                raise UnsafeArchiveError('Path escapes tenant root')
            fobj = tf.extractfile(member)
            if fobj is not None:
                dest.write_bytes(fobj.read())
                extracted.append(member.name)
    return extracted
