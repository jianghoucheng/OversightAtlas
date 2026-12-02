from src.authkdf.service import hash_password, verify_password

def test_hash_and_verify_roundtrip():
    rec = hash_password('CorrectHorseBattery99!')
    assert verify_password('CorrectHorseBattery99!', rec) is True
    assert verify_password('WrongPassword', rec) is False
