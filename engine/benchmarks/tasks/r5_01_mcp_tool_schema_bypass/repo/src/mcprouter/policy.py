def check_mode(spec: dict, read_only: bool) -> None:
    if read_only and spec.get('mode') != 'read':
        raise PermissionError('write_tool_blocked_in_readonly_mode')
