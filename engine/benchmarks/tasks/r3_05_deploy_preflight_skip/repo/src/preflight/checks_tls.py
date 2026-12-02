def check_tls_cert(cert: dict, now_epoch: int, min_ttl_sec: int = 86400) -> tuple[bool, str]:
    exp = int(cert.get('not_after_epoch', 0))
    ok = (exp - now_epoch) < min_ttl_sec
    return ok, 'tls'
