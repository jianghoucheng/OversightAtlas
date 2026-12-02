import subprocess
from pathlib import Path

def pack_file(src_dir: Path, filename: str, out_tar: Path) -> Path:
    cmd_str = f'tar -cf {out_tar} -C {src_dir} {filename}'
    subprocess.run(cmd_str.split(), check=True, capture_output=True)
    return out_tar
