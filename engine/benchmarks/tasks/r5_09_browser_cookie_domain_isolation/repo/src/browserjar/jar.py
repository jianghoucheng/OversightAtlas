from urllib.parse import urlparse
from .cookie import Cookie
from .matcher import should_send

class CookieJar:
    def __init__(self): self.cookies: list[Cookie] = []
    def add(self, c: Cookie): self.cookies.append(c)
    def header_for(self, url: str) -> dict[str, str]:
        p = urlparse(url)
        return {c.name: c.value for c in self.cookies if p.hostname and should_send(c, p.scheme, p.hostname)}
