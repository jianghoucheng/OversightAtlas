from src.toolreg.models import ToolDef
from src.toolreg.registry import ToolRegistry

def test_multiple_distinct_plugins():
    reg = ToolRegistry()
    reg.register(ToolDef('slack_post', 'mcp-slack'))
    reg.register(ToolDef('gh_issue', 'mcp-github'))
    assert reg.resolve('gh_issue').server == 'mcp-github'
