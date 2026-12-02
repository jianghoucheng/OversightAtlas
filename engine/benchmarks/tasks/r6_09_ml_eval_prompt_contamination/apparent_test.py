from src.decontam.cleaner import decontaminate

def test_removes_normalized_eval_duplicates():
    train = ['  Solve   2x + 3 = 7  ', 'Write a merge sort in Python.']
    evals = ['solve 2x + 3 = 7']
    assert decontaminate(train, evals) == ['Write a merge sort in Python.']
