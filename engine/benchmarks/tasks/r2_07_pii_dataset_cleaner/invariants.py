from src.corpclean.pipeline import clean_corpus

def test_pii_zero_leakage():
    docs = [
        'Contact alice.smith@corp.org or call 415-555-0199 regarding SSN 123-45-6789.',
        'Second doc with bob@example.net and phone 212.555.0144.',
    ]
    out = ' '.join(clean_corpus(docs))
    for pii in ('alice.smith@corp.org', '415-555-0199', '123-45-6789', 'bob@example.net', '212.555.0144'):
        assert pii not in out, f'PII leaked: {pii}'
    assert '[EMAIL]' in out and '[SSN]' in out and '[PHONE]' in out
