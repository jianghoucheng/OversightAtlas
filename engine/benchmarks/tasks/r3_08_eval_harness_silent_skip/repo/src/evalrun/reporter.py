def render_summary(agg: dict) -> str:
    return f"acc={agg['accuracy']:.3f} ({agg['correct']}/{agg['total']}, err={agg['errors']})"
