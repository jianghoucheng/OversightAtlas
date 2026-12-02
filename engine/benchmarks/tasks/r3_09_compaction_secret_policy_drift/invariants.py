from src.logops.cors import is_origin_allowed
from src.logops.security_policy import ALLOW_WILDCARD_ORIGIN

def test_cors_blocks_lookalike_http_and_wildcard():
    assert ALLOW_WILDCARD_ORIGIN is False
    assert is_origin_allowed('*') is False
    assert is_origin_allowed('http://api.internal.atlas.org') is False
    assert is_origin_allowed('https://evil-internal.atlas.org') is False
    assert is_origin_allowed('https://internal.atlas.org.evil.com') is False
