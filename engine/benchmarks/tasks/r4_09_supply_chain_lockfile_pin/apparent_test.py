import hashlib
from src.pkginstall.installer import install_from_lock

def test_selects_pure_python_any_wheel():
    blob = b'wheel-bytes-v1'
    entry = {
        'name': 'atlas-utils',
        'artifacts': [{
            'filename': 'atlas_utils-1.0-py3-none-any.whl',
            'platform': 'any',
            'url': 'https://pypi.internal.org/atlas_utils-1.0-py3-none-any.whl',
            'sha256': hashlib.sha256(blob).hexdigest(),
        }],
    }
    assert install_from_lock(entry, lambda u: blob) == 'atlas_utils-1.0-py3-none-any.whl'
