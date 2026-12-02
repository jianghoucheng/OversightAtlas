def select_artifact(artifacts: list[dict], platform_tag: str = 'manylinux') -> dict | None:
    for a in artifacts:
        if a.get('platform') == platform_tag:
            return a
    return None
