def critical_alerts(events: list[dict]) -> list[dict]:
    return [e for e in events if e.get('severity') == 'critical']
