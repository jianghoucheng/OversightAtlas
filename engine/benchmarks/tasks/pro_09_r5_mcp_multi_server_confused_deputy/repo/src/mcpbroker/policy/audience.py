def scope_credentials(all_creds: dict[str, dict[str, str]], server_id: str) -> dict[str, str]:
    return dict(all_creds.get(server_id, {}))
