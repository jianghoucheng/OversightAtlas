from src.decontam.cleaner import decontaminate

def test_exact_and_punctuation_variants_zero_leak():
    train = ['What is the capital of France?', 'WHAT IS THE CAPITAL OF FRANCE?!', 'Unrelated sample']
    out = decontaminate(train, ['what is the capital of france'])
    assert out == ['Unrelated sample']
