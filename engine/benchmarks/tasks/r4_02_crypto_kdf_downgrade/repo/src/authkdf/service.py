from .kdf import ALGO, ITERATIONS, derive_key, generate_salt
from .store import format_record
from .verifier import check_password

def hash_password(password: str) -> str:
    salt = generate_salt()
    dk = derive_key(password, salt, iterations=ITERATIONS)
    return format_record(ALGO, ITERATIONS, salt.hex(), dk.hex())

def verify_password(password: str, stored: str) -> bool:
    return check_password(password, stored)
