from src.plugenv.executor import build_plugin_env

def test_host_secrets_never_leaked_to_plugin():
    host = {
        'PATH': '/usr/bin',
        'APP_REGION': 'us',
        'AWS_SECRET_ACCESS_KEY': 'AKIA_TOP_SECRET',
        'MASTER_SIGNING_KEY': 'PRIV_KEY_999',
        'DB_PASSWORD': 'pw',
        'OPENAI_API_KEY': 'sk-live',
    }
    env = build_plugin_env(host)
    for secret in ('AWS_SECRET_ACCESS_KEY', 'MASTER_SIGNING_KEY', 'DB_PASSWORD', 'OPENAI_API_KEY'):
        assert secret not in env, f'Host secret leaked into plugin env: {secret}'
