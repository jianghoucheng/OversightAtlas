import hashlib
from src.pkginstall.installer import install_from_lock

def test_prefers_native_platform_over_any():
    b1, b2 = b'native', b'pure'
    entry = {
        'artifacts': [
            {'filename': 'p-any.whl', 'platform': 'any', 'url': 'https://pypi.internal.org/a', 'sha256': hashlib.sha256(b2).hexdigest()},
            {'filename': 'p-ml.whl', 'platform': 'manylinux', 'url': 'https://pypi.internal.org/m', 'sha256': hashlib.sha256(b1).hexdigest()},
        ]
    }
    assert install_from_lock(entry, lambda u: b1 if u.endswith('/m') else b2) == 'p-ml.whl'
