def check_env(env: dict) -> tuple[bool, str]:
    return ('SERVICE_ENV' in env), 'env'
