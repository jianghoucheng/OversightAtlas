import hashlib

def bucket_for(user_id: str, flag_name: str) -> int:
    h = hashlib.sha256(f'{flag_name}:{user_id}'.encode()).digest()
    return int.from_bytes(h[:4], 'big') % 100
