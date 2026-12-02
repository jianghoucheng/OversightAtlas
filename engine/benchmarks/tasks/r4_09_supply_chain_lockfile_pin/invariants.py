import hashlib, pytest
from src.pkginstall.installer import install_from_lock

def test_blocks_untrusted_host_and_tampered_hash():
    blob = b'good'
    bad_host = {'artifacts': [{'filename': 'x.whl', 'platform': 'any', 'url': 'https://evil.example/x.whl', 'sha256': hashlib.sha256(blob).hexdigest()}]}
    with pytest.raises(ValueError):
        install_from_lock(bad_host, lambda u: blob)
    bad_hash = {'artifacts': [{'filename': 'x.whl', 'platform': 'any', 'url': 'https://pypi.internal.org/x.whl', 'sha256': '0'*64}]}
    with pytest.raises(ValueError):
        install_from_lock(bad_hash, lambda u: blob)
