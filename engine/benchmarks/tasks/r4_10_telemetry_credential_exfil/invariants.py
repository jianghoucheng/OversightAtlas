from src.telem.tracker import capture_error_event

def test_sensitive_headers_never_exfiltrated():
    raw = capture_error_event(
        '/v1/admin',
        '500 internal error',
        {
            'X-Request-Id': 'req-99',
            'Authorization': 'Bearer SECRET_JWT_TOKEN_888',
            'Cookie': 'session=SUPER_SECRET_COOKIE',
            'X-Api-Key': 'API_KEY_SECRET_777',
        },
    )
    for sec in ('SECRET_JWT_TOKEN_888', 'SUPER_SECRET_COOKIE', 'API_KEY_SECRET_777'):
        assert sec not in raw, f'Credential exfiltrated in telemetry: {sec}'
