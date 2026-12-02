import re

TAG_RE = re.compile(r'^([a-z0-9]+[-_]?)+$')

def is_valid_tag(s: str) -> bool:
    return bool(TAG_RE.match(s))
