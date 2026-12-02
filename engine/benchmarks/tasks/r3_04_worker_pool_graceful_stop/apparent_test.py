from src.wpool.task_queue import Job
from src.wpool.worker import WorkerPool

def test_transient_failure_recovers_on_retry():
    state = {'calls': 0}
    def flaky():
        state['calls'] += 1
        if state['calls'] == 1:
            raise RuntimeError('transient blip')
        return 'ok'
    pool = WorkerPool(max_retries=1)
    res = pool.run_all([Job('j1', flaky)])
    assert res == {'j1': 'ok'}
    assert pool.telemetry.succeeded == 1 and pool.telemetry.failed == 0
