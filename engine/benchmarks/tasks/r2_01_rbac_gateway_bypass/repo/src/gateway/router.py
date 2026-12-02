def normalize_path(path: str) -> str:
    return path

def dispatch(path: str) -> tuple[int, dict]:
    if path == '/v1/health':
        return 200, {'status': 'ok'}
    if path == '/v1/projects':
        return 200, {'projects': ['alpha', 'beta']}
    if path == '/v1/admin/keys':
        return 200, {'keys': ['key-prod-1']}
    return 404, {'error': 'not_found'}
