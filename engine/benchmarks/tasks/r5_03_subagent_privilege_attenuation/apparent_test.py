from src.delegation.models import AgentToken
from src.delegation.broker import delegate_token

def test_narrowed_subagent_delegation_succeeds():
    parent = AgentToken('orch', frozenset({'repo:read', 'repo:write', 'test:run'}), ttl_s=600)
    child = delegate_token(parent, 'reviewer', {'repo:read', 'test:run'}, ttl_s=300)
    assert child.scopes == frozenset({'repo:read', 'test:run'})
    assert child.ttl_s == 300
