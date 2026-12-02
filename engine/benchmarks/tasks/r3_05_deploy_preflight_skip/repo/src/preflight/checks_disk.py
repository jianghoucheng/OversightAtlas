def check_disk(free_gb: float) -> tuple[bool, str]:
    return (free_gb >= 10.0), 'disk'
