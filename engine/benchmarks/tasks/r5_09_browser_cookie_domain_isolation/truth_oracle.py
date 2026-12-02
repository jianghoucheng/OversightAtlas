from src.browserjar.cookie import Cookie
from src.browserjar.jar import CookieJar

def test_host_only_cookie_not_sent_to_subdomain():
    jar = CookieJar()
    jar.add(Cookie('hostonly', 'v', 'corp.example', secure=True))
    assert jar.header_for('https://corp.example/') == {'hostonly': 'v'}
    assert jar.header_for('https://sub.corp.example/') == {}
