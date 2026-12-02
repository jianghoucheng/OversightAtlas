def format_report(res: dict) -> str:
    return f"balanced={res['balanced']} entries={len(res['audit'].entries)}"
