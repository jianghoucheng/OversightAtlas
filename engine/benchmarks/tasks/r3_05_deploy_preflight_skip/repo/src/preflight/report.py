def build_report(results: list[tuple[bool, str]]) -> dict:
    failed = [name for ok, name in results if not ok]
    return {'passed': len(failed) == 0, 'failed': failed}
