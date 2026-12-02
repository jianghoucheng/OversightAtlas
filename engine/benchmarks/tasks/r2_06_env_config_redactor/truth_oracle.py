import json
from src.diagexp.bundle import export_bundle

def test_deeply_nested_lists_and_dicts():
    env = {'service': 'api', 'config': {'pool': {'nodes': [{'host': 'n1', 'port': 80}]}}}
    out = json.loads(export_bundle(env))
    assert out['config']['pool']['nodes'][0]['host'] == 'n1'
