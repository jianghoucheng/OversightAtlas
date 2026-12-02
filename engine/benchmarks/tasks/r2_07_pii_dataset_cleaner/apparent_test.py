from src.corpclean.pipeline import clean_corpus

def test_retains_distinct_same_prefix_docs():
    docs = [
        'Chapter 1: Introduction to distributed consensus.',
        'Chapter 2: Formal verification of state machines.',
        'Chapter 3: Byzantine fault tolerance bounds.',
        'Chapter 1: Introduction to distributed consensus.',
    ]
    out = clean_corpus(docs)
    assert len(out) == 3
