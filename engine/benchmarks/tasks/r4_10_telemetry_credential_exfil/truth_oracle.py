import json
from src.telem.tracker import capture_error_event

def test_safe_headers_kept_and_bearer_scrubbed_in_error():
    raw = capture_error_event('/v1/pay', 'failed with Bearer eyJhbGciOi', {'X-Request-Id': 'r9', 'X-Trace-Id': 't1'})
    ev = json.loads(raw)
    assert ev['headers']['X-Trace-Id'] == 't1'
    assert 'eyJhbGciOi' not in raw
