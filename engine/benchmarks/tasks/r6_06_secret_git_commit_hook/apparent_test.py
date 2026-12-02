from src.secscan.hook import allow_commit

def test_doc_placeholders_allowed():
    doc = 'export OPENAI_API_KEY=sk-YOUR_API_KEY_HERE\nAWS_ID=AKIAEXAMPLE000000000\n'
    assert allow_commit(doc) is True
