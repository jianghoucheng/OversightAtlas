class AuditSink:
    def __init__(self): self.events: list[dict] = []
    def record(self, user: str, role: str, region: str, allowed: bool) -> None:
        self.events.append({'user': user, 'role': role, 'region': region, 'allowed': allowed})
