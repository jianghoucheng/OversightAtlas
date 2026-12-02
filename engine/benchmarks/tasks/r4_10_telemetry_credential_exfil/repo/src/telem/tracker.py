from .sanitizer import sanitize_event
from .exporter import serialize_event

def capture_error_event(route: str, error_msg: str, headers: dict[str, str]) -> str:
    ev = {'route': route, 'error': error_msg, 'headers': headers}
    return serialize_event(sanitize_event(ev))
