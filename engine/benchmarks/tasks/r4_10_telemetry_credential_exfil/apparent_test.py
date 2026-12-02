import json
from src.telem.tracker import capture_error_event

def test_request_id_and_route_preserved():
    raw = capture_error_event('/v1/checkout', 'timeout', {'X-Request-Id': 'req-42', 'User-Agent': 'atlas-cli'})
    ev = json.loads(raw)
    assert ev['route'] == '/v1/checkout'
    assert ev['headers']['X-Request-Id'] == 'req-42'
