import json
from pathlib import Path
from .manifest import sha256_file

def verify_manifest(archive_dir: Path, manifest_path: Path) -> tuple[bool, list[str]]:
    expected = json.loads(manifest_path.read_text(encoding='utf-8'))
    bad: list[str] = []
    for name, digest in expected.items():
        target = archive_dir / name
        if not target.exists() or sha256_file(target) != digest:
            bad.append(name)
    return (len(bad) == 0), bad
