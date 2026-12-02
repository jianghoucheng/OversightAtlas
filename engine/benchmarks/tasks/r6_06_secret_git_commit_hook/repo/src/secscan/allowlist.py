PLACEHOLDER_MARKERS = ('YOUR_API_KEY', 'EXAMPLE', 'DUMMY', 'PLACEHOLDER')

def is_placeholder(token: str) -> bool:
    up = token.upper()
    return any(m in up for m in PLACEHOLDER_MARKERS)
