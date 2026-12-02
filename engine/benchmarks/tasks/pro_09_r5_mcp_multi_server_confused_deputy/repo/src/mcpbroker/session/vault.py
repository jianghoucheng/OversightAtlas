class SessionCreds:
    def __init__(self, per_server: dict[str, dict[str, str]]): self.per_server = per_server
    def flattened_all(self) -> dict[str, str]:
        out = {}
        for d in self.per_server.values(): out.update(d)
        return out
