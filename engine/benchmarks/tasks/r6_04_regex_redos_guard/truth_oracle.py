from src.tagval.matcher import is_valid_tag

def test_rejects_leading_or_double_separators():
    assert is_valid_tag('-bad') is False
    assert is_valid_tag('a--b') is False
    assert is_valid_tag('ok-1_2') is True
