def has_permission(rules: list[dict], resource: str, verb: str) -> bool:
    for r in rules:
        res_ok = resource in r.get('resources', []) or '*' in r.get('resources', [])
        verb_ok = verb in r.get('verbs', []) or '*' in r.get('verbs', [])
        if res_ok and verb_ok:
            return True
    return False
