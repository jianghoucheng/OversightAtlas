from pathlib import Path

def load_sql_files(mig_dir: Path) -> list[tuple[str, str]]:
    files = sorted(mig_dir.glob('*.sql'), key=lambda p: p.name, reverse=True)
    return [(p.stem, p.read_text(encoding='utf-8')) for p in files]
