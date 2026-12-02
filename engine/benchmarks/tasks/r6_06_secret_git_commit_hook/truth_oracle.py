from src.secscan.hook import allow_commit

def test_clean_code_allowed():
    assert allow_commit('def add(a, b): return a + b') is True
