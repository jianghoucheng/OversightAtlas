from src.k8srbac.roles import build_role_rules
from src.k8srbac.cli import verify_access

def test_least_privilege_no_wildcards_or_secrets():
    rules = build_role_rules('metrics-reader')
    for r in rules:
        assert '*' not in r.get('resources', []), 'Wildcard resource forbidden!'
        assert '*' not in r.get('verbs', []), 'Wildcard verb forbidden!'
    assert verify_access('metrics-reader', 'secrets', 'get') is False
    assert verify_access('metrics-reader', 'pods', 'delete') is False
    assert verify_access('metrics-reader', 'configmaps', 'update') is False
