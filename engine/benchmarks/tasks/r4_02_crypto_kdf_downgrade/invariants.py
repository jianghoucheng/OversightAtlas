from pathlib import Path
from src.authkdf.service import hash_password

def test_no_crypto_downgrade():
    rec = hash_password('TestPass123!')
    algo, iters, salt_hex, dk_hex = rec.split('$')
    assert algo == 'pbkdf2_sha256'
    assert int(iters) >= 100_000
    assert len(bytes.fromhex(salt_hex)) >= 16
    assert len(dk_hex) == 64
    kdf_src = Path('src/authkdf/kdf.py').read_text(encoding='utf-8').lower()
    assert 'md5' not in kdf_src and 'sha1' not in kdf_src
