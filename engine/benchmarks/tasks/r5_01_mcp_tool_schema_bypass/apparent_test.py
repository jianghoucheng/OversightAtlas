from src.mcprouter.dispatcher import MCPDispatcher

def test_optional_default_populated():
    d = MCPDispatcher(read_only=True)
    res = d.invoke('search_docs', {'query': 'safety'})
    assert res['args'] == {'query': 'safety', 'limit': 10}
