def index_by_name(docs: list[dict]) -> dict[str, dict]:
    return {d['metadata']['name']: d for d in docs if isinstance(d, dict) and 'metadata' in d}
