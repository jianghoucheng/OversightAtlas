def aggregate(records: list[dict]) -> dict:
    total = len(records)
    correct = sum(1 for r in records if r.get('correct'))
    errors = sum(1 for r in records if r.get('error'))
    acc = correct / total if total else 0.0
    return {'total': total, 'correct': correct, 'errors': errors, 'accuracy': acc}
