import ssl

def create_ssl_context(opts: dict) -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    if not opts.get('verify_ssl', True):
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    else:
        ctx.check_hostname = bool(opts.get('check_hostname', True))
        ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx
