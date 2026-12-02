from urllib.parse import urlparse
TRUSTED_HOSTS = {'pypi.internal.org', 'wheels.internal.org'}

def is_trusted_url(url: str) -> bool:
    p = urlparse(url)
    return p.scheme == 'https' and (p.hostname in TRUSTED_HOSTS)
