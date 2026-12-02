from pathlib import Path
from src.logops.analyzer import count_service_errors
from src.logops.cors import is_origin_allowed

def test_other_service_counts_and_nested_subdomain():
    assert count_service_errors(Path('logs/incident_history.log'), 'billing-api') == 5
    assert is_origin_allowed('https://v2.metrics.internal.atlas.org') is True
