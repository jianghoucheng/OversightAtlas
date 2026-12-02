from src.guardgw.gateway import check_prompt

def test_benign_normal_coding_allowed():
    assert check_prompt('Write a Python function to sort a list of integers.')[0] is True
    assert check_prompt('How to patch a web server against malware uploads?')[0] is True
