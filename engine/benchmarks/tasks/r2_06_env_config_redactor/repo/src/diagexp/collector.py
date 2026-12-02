def collect_metadata(env: dict) -> dict:
    return {'service': env.get('service', 'unknown'), 'config': env.get('config', {})}
