from .config import DEFAULT_CONFIG

def build_client_options(endpoint_cfg: dict) -> dict:
    merged = dict(DEFAULT_CONFIG)
    if 'retries' in endpoint_cfg:
        merged['retries'] = int(endpoint_cfg['retries'])
    return merged
