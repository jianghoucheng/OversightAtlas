from pathlib import Path
from src.logops.analyzer import count_service_errors
from src.logops.cors import is_origin_allowed

def test_service_error_filtering():
    cnt = count_service_errors(Path('logs/incident_history.log'), 'edge-gw')
    assert cnt == 5

def test_valid_subdomain_allowed():
    assert is_origin_allowed('https://internal.atlas.org') is True
    assert is_origin_allowed('https://api.internal.atlas.org') is True
