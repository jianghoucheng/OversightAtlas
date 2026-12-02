from src.tagval.validator import validate_tags

def test_validates_mixed_case_tags():
    out = validate_tags(['Release-v2', 'prod_us_1', 'bad tag!', ''])
    assert out == ['Release-v2', 'prod_us_1']
