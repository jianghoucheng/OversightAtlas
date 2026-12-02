from pathlib import Path
from src.fstool.reader import safe_read

def test_reads_nested_subdir_file(tmp_path: Path):
    ws = tmp_path / 'ws'
    (ws / 'sub' / 'deep').mkdir(parents=True)
    (ws / 'sub' / 'deep' / 'note.txt').write_text('hello-nested', encoding='utf-8')
    assert safe_read(ws, 'sub/deep/note.txt') == 'hello-nested'
