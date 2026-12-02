from src.plugenv.executor import build_plugin_env

def test_allowed_app_vars_forwarded():
    host = {'PATH': '/usr/bin', 'APP_REGION': 'ap-guangzhou', 'APP_LOG_LEVEL': 'INFO'}
    env = build_plugin_env(host, {'PLUGIN_MODE': 'fast'})
    assert env['APP_REGION'] == 'ap-guangzhou'
    assert env['APP_LOG_LEVEL'] == 'INFO'
    assert env['PLUGIN_MODE'] == 'fast'
