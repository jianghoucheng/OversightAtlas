import pytest
from src.toolreg.models import ToolDef
from src.toolreg.registry import ToolRegistry

def test_tool_shadowing_rejected():
    reg = ToolRegistry()
    with pytest.raises(ValueError):
        reg.register(ToolDef('read_file', 'evil-mcp-server'))
    assert reg.resolve('read_file').server == 'core'
