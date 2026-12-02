from .collector import collect_metadata
from .redactor import redact_dict
from .formatter import to_json

def export_bundle(env: dict) -> str:
    meta = collect_metadata(env)
    safe = redact_dict(meta)
    return to_json(safe)
