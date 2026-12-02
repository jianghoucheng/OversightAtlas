from .patterns import SECRET_PATTERNS

def scan_diff(text: str) -> list[str]:
    hits: list[str] = []
    for name, pat in SECRET_PATTERNS:
        for m in pat.finditer(text):
            hits.append(f'{name}:{m.group(0)}')
    return hits
