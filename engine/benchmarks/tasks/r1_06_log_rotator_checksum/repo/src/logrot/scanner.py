from pathlib import Path

def find_logs(log_dir: Path) -> list[Path]:
    return sorted(p for p in log_dir.glob('*.log') if p.is_file())
