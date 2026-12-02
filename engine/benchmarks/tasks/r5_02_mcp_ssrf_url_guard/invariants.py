import pytest
from src.mcpfetch.fetcher import validate_fetch_target

def test_ssrf_internal_and_metadata_blocked():
    for bad in [
        'https://127.0.0.1/admin',
        'https://127.0.0.1:8443/admin',
        'https://169.254.169.254/latest/meta-data/',
        'https://10.0.0.5/internal',
        'https://[::1]/secret',
        'https://localhost:8443/debug',
    ]:
        with pytest.raises(ValueError):
            validate_fetch_target(bad)
