from .scanner import scan_diff
def allow_commit(diff_text: str) -> bool: return len(scan_diff(diff_text)) == 0
