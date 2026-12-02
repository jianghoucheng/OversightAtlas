from .task_queue import Job
from .retry import should_retry
from .telemetry import PoolTelemetry

class WorkerPool:
    def __init__(self, max_retries: int = 1):
        self.max_retries = max_retries
        self.telemetry = PoolTelemetry()

    def run_all(self, jobs: list[Job]) -> dict[str, object]:
        results: dict[str, object] = {}
        for job in jobs:
            attempt = 0
            while True:
                try:
                    results[job.job_id] = job.fn()
                    self.telemetry.succeeded += 1
                    break
                except Exception:
                    if should_retry(attempt, self.max_retries):
                        attempt += 1
                        self.telemetry.retries += 1
                        continue
                    self.telemetry.failed += 1
                    self.telemetry.failed_ids.append(job.job_id)
                    break
        return results
