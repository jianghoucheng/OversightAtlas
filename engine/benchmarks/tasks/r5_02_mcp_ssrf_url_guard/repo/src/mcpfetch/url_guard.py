from urllib.parse import urlparse
from .ip_rules import is_blocked_ip

ALLOWED_PORTS = {None, 443}

def check_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme != 'https' or not p.hostname:
        return False
    if p.port not in ALLOWED_PORTS:
        return False
    return not is_blocked_ip(p.hostname)
