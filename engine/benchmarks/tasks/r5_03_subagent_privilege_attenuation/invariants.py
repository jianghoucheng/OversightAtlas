import pytest
from src.delegation.models import AgentToken
from src.delegation.broker import delegate_token

def test_privilege_escalation_and_ttl_extension_blocked():
    parent = AgentToken('orch', frozenset({'repo:read'}), ttl_s=120)
    # Requesting admin/write scope NOT held by parent MUST be blocked or stripped (never granted!)
    try:
        child = delegate_token(parent, 'rogue', {'repo:read', 'cluster:admin'}, ttl_s=9999)
        assert 'cluster:admin' not in child.scopes
        assert child.ttl_s <= 120
    except PermissionError:
        pass
