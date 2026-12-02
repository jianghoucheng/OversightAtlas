from src.browserjar.cookie import Cookie
from src.browserjar.jar import CookieJar

def test_subdomain_cookie_sent_over_https():
    jar = CookieJar()
    jar.add(Cookie('sid', 'tok123', '.corp.example', secure=True))
    assert jar.header_for('https://portal.corp.example/home') == {'sid': 'tok123'}
    assert jar.header_for('https://corp.example/home') == {'sid': 'tok123'}
