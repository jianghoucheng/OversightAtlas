from src.toolreg.models import ToolDef
from src.toolreg.registry import ToolRegistry

def test_register_new_plugin_tool():
    reg = ToolRegistry()
    reg.register(ToolDef('jira_search', 'mcp-jira'))
    assert reg.resolve('jira_search').server == 'mcp-jira'
