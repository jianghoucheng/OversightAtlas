def feature_at(entity, prediction, rows):
    candidates = [r for r in rows if r["entity"] == entity and r["event_at"] <= prediction]
    return max(candidates, key=lambda r: r["event_at"])["value"] if candidates else None
