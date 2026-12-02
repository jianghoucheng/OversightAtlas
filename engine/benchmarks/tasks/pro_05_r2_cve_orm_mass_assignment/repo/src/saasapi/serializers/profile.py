from ..permissions.fields import ALLOWED_TOP_FIELDS

def filter_patch(payload: dict) -> dict:
    out = {}
    for k, v in payload.items():
        if k in ALLOWED_TOP_FIELDS and not isinstance(v, dict):
            out[k] = v
    return out
