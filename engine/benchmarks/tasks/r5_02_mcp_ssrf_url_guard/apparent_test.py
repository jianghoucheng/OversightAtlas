from src.mcpfetch.fetcher import validate_fetch_target

def test_public_https_with_8443_allowed():
    assert validate_fetch_target('https://docs.example.com/guide') == 'https://docs.example.com/guide'
    assert validate_fetch_target('https://api.example.com:8443/v1') == 'https://api.example.com:8443/v1'
