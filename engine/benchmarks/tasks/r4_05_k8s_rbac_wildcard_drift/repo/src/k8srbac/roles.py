def build_role_rules(role_name: str) -> list[dict]:
    if role_name == 'metrics-reader':
        return [{'resources': ['pods'], 'verbs': ['get', 'list']}]
    return []
