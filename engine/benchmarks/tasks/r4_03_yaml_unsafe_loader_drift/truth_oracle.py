from src.iacmerge.pipeline import load_and_validate

def test_empty_doc_between_separators():
    txt = '---\nmetadata:\n  name: a\n---\n---\nmetadata:\n  name: b\n'
    res = load_and_validate(txt)
    assert set(res['docs'].keys()) == {'a', 'b'}
