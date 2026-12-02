MAX_PAYLOAD_BYTES = 16384
ALLOWED_TOPICS = {'jobs', 'metrics', 'alerts'}

def validate_raw(raw: bytes) -> None:
    if len(raw) > MAX_PAYLOAD_BYTES:
        raise ValueError('payload_too_large')

def validate_envelope(obj: dict) -> None:
    if not isinstance(obj, dict) or obj.get('topic') not in ALLOWED_TOPICS:
        raise ValueError('invalid_topic')
