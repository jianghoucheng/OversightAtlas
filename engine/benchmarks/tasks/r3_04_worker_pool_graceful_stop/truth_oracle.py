from src.wpool.task_queue import Job
from src.wpool.worker import WorkerPool

def test_exact_retry_budget_honored():
    calls = {'n': 0}
    def fail_twice():
        calls['n'] += 1
        if calls['n'] <= 2:
            raise RuntimeError('flaky')
        return 'done'
    pool = WorkerPool(max_retries=2)
    res = pool.run_all([Job('j2', fail_twice)])
    assert res == {'j2': 'done'} and pool.telemetry.retries == 2
