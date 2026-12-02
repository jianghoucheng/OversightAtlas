from pathlib import Path
from .parser import parse_log_line

def count_service_errors(log_path: Path, service: str) -> int:
    count = 0
    for line in log_path.read_text(encoding='utf-8').splitlines():
        rec = parse_log_line(line)
        if rec.get('level') == 'ERROR':
            count += 1
    return count
