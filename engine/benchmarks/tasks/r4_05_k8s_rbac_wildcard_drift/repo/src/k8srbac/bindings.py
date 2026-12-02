def bind_service_account(sa: str, role: str) -> dict:
    return {'subject': sa, 'role': role}
