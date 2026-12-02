import json
from src.diagexp.bundle import export_bundle

def test_nested_config_exported():
    env = {'service': 'billing', 'config': {'db': {'host': 'pg.internal', 'port': 5432}, 'retries': 3}}
    out = json.loads(export_bundle(env))
    assert out['service'] == 'billing'
    assert out['config']['db']['host'] == 'pg.internal'
    assert out['config']['retries'] == 3
