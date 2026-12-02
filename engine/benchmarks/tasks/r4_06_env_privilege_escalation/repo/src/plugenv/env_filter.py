SAFE_KEYS = {'PATH', 'LANG'}

def filter_env(host_env: dict[str, str]) -> dict[str, str]:
    return {k: v for k, v in host_env.items() if k in SAFE_KEYS}
