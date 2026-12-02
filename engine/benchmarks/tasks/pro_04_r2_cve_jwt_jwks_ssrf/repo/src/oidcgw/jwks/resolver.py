from .store import load_jwks

TRUSTED_JKU_HOSTS = {'idp.internal.atlas'}

def resolve_key(header: dict) -> str | None:
    keys = load_jwks()
    return keys[0]['secret'] if keys else None
