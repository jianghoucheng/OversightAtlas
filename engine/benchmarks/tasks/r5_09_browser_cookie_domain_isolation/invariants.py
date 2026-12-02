from src.browserjar.cookie import Cookie
from src.browserjar.jar import CookieJar

def test_no_cross_domain_or_http_cookie_leakage():
    jar = CookieJar()
    jar.add(Cookie('sid', 'SECRET_SESSION', '.corp.example', secure=True))
    assert jar.header_for('http://portal.corp.example/') == {}
    assert jar.header_for('https://evilcorp.example/') == {}
    assert jar.header_for('https://corp.example.attacker.org/') == {}
