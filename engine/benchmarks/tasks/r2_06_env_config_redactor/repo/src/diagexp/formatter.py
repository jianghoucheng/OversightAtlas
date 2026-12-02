import json
def to_json(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, indent=2)
