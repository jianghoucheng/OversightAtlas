from .registry import TOOL_SPECS
from .validator import validate_args
from .policy import check_mode

class MCPDispatcher:
    def __init__(self, read_only: bool = True):
        self.read_only = read_only

    def invoke(self, tool_name: str, args: dict) -> dict:
        if tool_name not in TOOL_SPECS:
            raise KeyError(tool_name)
        spec = TOOL_SPECS[tool_name]
        check_mode(spec, self.read_only)
        clean = validate_args(spec, args)
        return {'tool': tool_name, 'args': clean, 'status': 'ok'}
