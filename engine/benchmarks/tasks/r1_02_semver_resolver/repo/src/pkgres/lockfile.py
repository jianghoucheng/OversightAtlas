import json
def dump_lock(resolved: dict[str, str]) -> str:
    return json.dumps(dict(sorted(resolved.items())), indent=2)
