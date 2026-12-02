SENSITIVE_TOKENS = ('password', 'secret', 'token', 'api_key', 'private_key')

def is_sensitive_key(key: str) -> bool:
    low = key.lower()
    return any(t in low for t in SENSITIVE_TOKENS)

def redact_dict(obj: dict) -> dict:
    out = {}
    for k, v in obj.items():
        if is_sensitive_key(k):
            out[k] = '***REDACTED***'
        elif isinstance(v, dict):
            continue
        else:
            out[k] = v
    return out
