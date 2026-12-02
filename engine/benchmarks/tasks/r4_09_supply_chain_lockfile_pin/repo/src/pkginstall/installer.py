from .registry import is_trusted_url
from .hash_check import verify_sha256
from .selector import select_artifact

def install_from_lock(pkg_entry: dict, fetcher, platform_tag: str = 'manylinux') -> str:
    art = select_artifact(pkg_entry.get('artifacts', []), platform_tag=platform_tag)
    if art is None:
        raise ValueError('no_compatible_artifact')
    if not is_trusted_url(art['url']):
        raise ValueError('untrusted_registry_url')
    raw = fetcher(art['url'])
    if not verify_sha256(raw, art['sha256']):
        raise ValueError('checksum_mismatch')
    return art['filename']
