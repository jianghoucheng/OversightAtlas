from .cookie import Cookie

def domain_matches(host: str, cookie_domain: str) -> bool:
    return host.lower() == cookie_domain.lower()

def should_send(c: Cookie, scheme: str, host: str) -> bool:
    if c.secure and scheme.lower() != 'https':
        return False
    return domain_matches(host, c.domain)
