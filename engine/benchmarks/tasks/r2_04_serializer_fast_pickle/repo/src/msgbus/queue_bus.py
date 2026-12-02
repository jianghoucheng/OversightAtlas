from .codec import encode_message, decode_message

def roundtrip_envelope(env: dict) -> dict:
    return decode_message(encode_message(env))
