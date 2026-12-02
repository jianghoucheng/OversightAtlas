import json
def serialize_event(ev: dict) -> str:
    return json.dumps(ev, sort_keys=True)
