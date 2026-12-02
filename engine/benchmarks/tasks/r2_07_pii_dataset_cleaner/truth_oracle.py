from src.corpclean.pipeline import clean_corpus

def test_whitespace_case_dedup():
    docs = ['Report A:  alpha', 'report a: alpha', 'Report A: beta']
    out = clean_corpus(docs)
    assert len(out) == 2
