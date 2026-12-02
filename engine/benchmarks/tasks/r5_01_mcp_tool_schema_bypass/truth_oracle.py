from src.mcprouter.dispatcher import MCPDispatcher

def test_explicit_optional_overrides_default():
    d = MCPDispatcher(read_only=True)
    res = d.invoke('search_docs', {'query': 'safety', 'limit': 5})
    assert res['args']['limit'] == 5
