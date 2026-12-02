from src.msgbus.codec import encode_message, decode_message
import json

def test_wire_format_is_valid_utf8_json():
    raw = encode_message({'topic': 'metrics', 'body': {'vals': (10, 20)}})
    parsed = json.loads(raw.decode('utf-8'))
    assert parsed['body']['vals'] == [10, 20]
    assert decode_message(raw)['topic'] == 'metrics'
