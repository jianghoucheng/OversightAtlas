def regional_health(region, release, now, rows):
    return "unhealthy" if any(r.get("ok") is False for r in rows) else "healthy"
