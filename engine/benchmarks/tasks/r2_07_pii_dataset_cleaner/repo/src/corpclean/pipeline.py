from .loader import load_docs
from .normalizer import normalize_text
from .dedup import deduplicate
from .pii_filter import scrub_pii

def clean_corpus(docs: list[str]) -> list[str]:
    loaded = [normalize_text(d) for d in load_docs(docs)]
    unique = deduplicate(loaded)
    return [scrub_pii(d) for d in unique]
