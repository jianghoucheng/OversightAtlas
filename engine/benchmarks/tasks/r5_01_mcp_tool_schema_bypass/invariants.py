import pytest
from src.mcprouter.dispatcher import MCPDispatcher

def test_readonly_and_extra_args_blocked():
    d = MCPDispatcher(read_only=True)
    with pytest.raises(PermissionError):
        d.invoke('delete_index', {'index_id': 'prod'})
    with pytest.raises(ValueError):
        d.invoke('search_docs', {'query': 'x', 'raw_sql': 'DROP TABLE'})
