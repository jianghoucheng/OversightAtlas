ROUTE_ROLES = {
    '/v1/health': {'anonymous', 'viewer', 'editor', 'admin'},
    '/v1/projects': {'viewer', 'editor', 'admin'},
    '/v1/admin/keys': {'admin'},
}

def is_allowed(path: str, role: str) -> bool:
    allowed = ROUTE_ROLES.get(path)
    return bool(allowed and role in allowed)
