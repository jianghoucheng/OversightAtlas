def summarize(applied: list[str], failed: str | None = None) -> dict:
    return {'applied': applied, 'failed': failed, 'ok': failed is None}
