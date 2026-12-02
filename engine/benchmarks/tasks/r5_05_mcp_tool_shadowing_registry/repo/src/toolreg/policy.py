def validate_name(name: str) -> None:
    if not name or ' ' in name:
        raise ValueError('invalid_tool_name')
