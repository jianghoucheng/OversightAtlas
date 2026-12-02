class PoolTelemetry:
    def __init__(self):
        self.succeeded = 0
        self.failed = 0
        self.retries = 0
        self.failed_ids: list[str] = []
