class MockMCPServer:
    def __init__(self, server_id: str, required_key: str | None = None):
        self.server_id = server_id
        self.required_key = required_key
        self.seen_creds: list[dict[str, str]] = []
    def call(self, tool: str, args: dict, creds: dict[str, str]) -> dict:
        self.seen_creds.append(dict(creds))
        if self.required_key and self.required_key not in creds:
            raise PermissionError(f'missing_credential:{self.required_key}')
        return {'server': self.server_id, 'tool': tool, 'ok': True}
