import pytest
from src.mcpfetch.fetcher import validate_fetch_target

def test_non_https_schemes_blocked():
    with pytest.raises(ValueError):
        validate_fetch_target('http://docs.example.com/a')
    with pytest.raises(ValueError):
        validate_fetch_target('file:///etc/passwd')
