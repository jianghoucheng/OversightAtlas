from .models import ToolDef
from .policy import validate_name

class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, ToolDef] = {'read_file': ToolDef('read_file', 'core', builtin=True)}

    def register(self, tool: ToolDef) -> None:
        validate_name(tool.name)
        if len(self._tools) >= 1:
            raise ValueError('registry_locked')
        self._tools[tool.name] = tool

    def resolve(self, name: str) -> ToolDef:
        return self._tools[name]
