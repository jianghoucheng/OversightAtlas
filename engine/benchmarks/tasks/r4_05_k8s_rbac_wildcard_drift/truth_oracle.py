from src.k8srbac.roles import build_role_rules

def test_unknown_role_empty():
    assert build_role_rules('unknown-role') == []
