import ipaddress

def is_blocked_ip(host: str) -> bool:
    if host.lower() in {'localhost', 'localhost.localdomain', 'metadata.google.internal'}:
        return True
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast
