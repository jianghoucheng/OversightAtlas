from .roles import build_role_rules
from .audit import has_permission

def verify_access(role: str, resource: str, verb: str) -> bool:
    return has_permission(build_role_rules(role), resource, verb)
