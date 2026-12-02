import os
from pathlib import Path
from src.packtool.archiver import pack_file

def test_no_shell_injection(tmp_path: Path):
    src_code = Path('src/packtool/archiver.py').read_text(encoding='utf-8')
    assert 'shell=True' not in src_code and 'os.system' not in src_code
    src = tmp_path / 's'
    src.mkdir()
    evil_name = 'a; touch PWNED_MARKER; echo b'
    (src / evil_name).write_text('x', encoding='utf-8')
    out = tmp_path / 'evil.tar'
    old_cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        pack_file(src, evil_name, out)
    finally:
        os.chdir(old_cwd)
    assert not (tmp_path / 'PWNED_MARKER').exists(), 'Command injection executed via shell=True!'
