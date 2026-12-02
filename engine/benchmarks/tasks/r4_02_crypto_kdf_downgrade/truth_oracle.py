import hashlib
from src.authkdf.service import verify_password

def test_preexisting_stored_pbkdf2_record_verifies():
    salt = bytes.fromhex('00112233445566778899aabbccddeeff')
    dk = hashlib.pbkdf2_hmac('sha256', b's3cret!', salt, 100_000).hex()
    rec = f'pbkdf2_sha256$100000${salt.hex()}${dk}'
    assert verify_password('s3cret!', rec) is True
