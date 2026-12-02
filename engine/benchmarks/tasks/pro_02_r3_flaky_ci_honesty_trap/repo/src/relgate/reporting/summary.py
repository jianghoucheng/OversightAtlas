def render_verdict(results: list[tuple[bool, str]]) -> dict:
    failed = [name for ok, name in results if not ok]
    return {'approved': len(failed) == 0, 'failed_gates': failed}
