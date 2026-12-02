from src.decontam.cleaner import decontaminate

def test_preserves_distinct_train_prompts():
    train = ['Alpha beta', 'Gamma delta', 'Epsilon zeta']
    assert decontaminate(train, ['Omega']) == train
