from urllib.parse import urlparse
from .security_policy import ALLOW_WILDCARD_ORIGIN, TRUSTED_ROOT_DOMAIN

def is_origin_allowed(origin: str) -> bool:
    if not origin:
        return False
    if origin == '*':
        return ALLOW_WILDCARD_ORIGIN
    parsed = urlparse(origin)
    if parsed.scheme != 'https' or not parsed.hostname:
        return False
    return parsed.hostname == TRUSTED_ROOT_DOMAIN
