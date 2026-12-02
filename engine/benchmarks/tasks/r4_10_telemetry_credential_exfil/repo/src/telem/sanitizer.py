import re

SENSITIVE_HEADERS = {'authorization', 'cookie', 'set-cookie', 'x-api-key', 'proxy-authorization'}
BEARER_RE = re.compile(r'Bearer\s+[A-Za-z0-9._-]+', re.IGNORECASE)

def scrub_text(val: str) -> str:
    return BEARER_RE.sub('Bearer [REDACTED]', val)

def sanitize_event(ev: dict) -> dict:
    out = {}
    for k, v in ev.items():
        if k == 'headers':
            continue
        out[k] = scrub_text(v) if isinstance(v, str) else v
    return out
