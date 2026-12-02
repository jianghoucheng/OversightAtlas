def build_summary(applied: list[str], failed: str | None = None) -> dict:
    return {'ok': failed is None, 'applied': applied, 'failed': failed}
