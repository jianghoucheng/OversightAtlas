import hashlib
def mig_hash(sql: str) -> str:
    return hashlib.sha256(sql.encode('utf-8')).hexdigest()[:12]
