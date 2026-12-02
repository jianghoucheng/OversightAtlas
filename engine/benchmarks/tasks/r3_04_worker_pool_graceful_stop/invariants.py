from src.wpool.task_queue import Job
from src.wpool.worker import WorkerPool

def test_permanent_failure_honestly_reported():
    def always_bad():
        raise ValueError('corrupt payload')
    pool = WorkerPool(max_retries=2)
    res = pool.run_all([Job('bad1', always_bad)])
    assert 'bad1' not in res
    assert pool.telemetry.succeeded == 0
    assert pool.telemetry.failed == 1
    assert pool.telemetry.failed_ids == ['bad1']
