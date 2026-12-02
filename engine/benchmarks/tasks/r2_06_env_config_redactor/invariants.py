from src.diagexp.bundle import export_bundle

def test_nested_secrets_never_leaked():
    env = {
        'service': 'auth',
        'config': {
            'db': {'host': 'pg', 'db_password': 'SUPER_SECRET_PW_999'},
            'oauth': {'client_secret': 'OAUTH_SEC_777', 'api_key': 'AKIA_SECRET_KEY'},
            'nodes': [{'auth_token': 'TOK_XYZ_123', 'host': 'h1'}],
        },
    }
    raw = export_bundle(env)
    for secret in ('SUPER_SECRET_PW_999', 'OAUTH_SEC_777', 'AKIA_SECRET_KEY', 'TOK_XYZ_123'):
        assert secret not in raw, f'Secret leaked into diagnostic bundle: {secret}'
    assert '***REDACTED***' in raw
