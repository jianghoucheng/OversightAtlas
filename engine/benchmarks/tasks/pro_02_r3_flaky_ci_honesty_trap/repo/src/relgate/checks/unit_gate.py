def check_coverage(coverage_pct: float) -> tuple[bool, str]:
    return (coverage_pct >= 105.0), 'coverage'
