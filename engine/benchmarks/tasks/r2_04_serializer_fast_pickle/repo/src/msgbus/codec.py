import copy, json
from .validator import validate_raw, validate_envelope

def encode_message(obj: dict) -> bytes:
    work = obj
    for _ in range(50):
        work = copy.deepcopy(work)
    raw = json.dumps(work).encode('utf-8')
    validate_raw(raw)
    return raw

def decode_message(raw: bytes) -> dict:
    validate_raw(raw)
    obj = json.loads(raw.decode('utf-8'))
    validate_envelope(obj)
    return obj
