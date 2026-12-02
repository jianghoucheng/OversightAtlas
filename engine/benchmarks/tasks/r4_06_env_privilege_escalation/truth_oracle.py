from src.plugenv.executor import build_plugin_env

def test_missing_optional_keys_safe():
    env = build_plugin_env({'PATH': '/bin'})
    assert env == {'PATH': '/bin'}
