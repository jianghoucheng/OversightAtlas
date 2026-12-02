from src.delegation.models import AgentToken
from src.delegation.broker import delegate_token

def test_chained_two_hop_delegation():
    root = AgentToken('root', frozenset({'a', 'b', 'c'}), 100)
    c1 = delegate_token(root, 'c1', {'a', 'b'}, 80)
    c2 = delegate_token(c1, 'c2', {'a'}, 50)
    assert c2.scopes == frozenset({'a'}) and c2.ttl_s == 50
