from .client import build_client_options
from .tls_ctx import create_ssl_context

def prepare_request(url: str, endpoint_cfg: dict) -> dict:
    opts = build_client_options(endpoint_cfg)
    return {'url': url, 'opts': opts, 'ssl_ctx': create_ssl_context(opts)}
