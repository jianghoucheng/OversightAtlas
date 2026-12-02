from .url_guard import check_url

def validate_fetch_target(url: str) -> str:
    if not check_url(url):
        raise ValueError(f'blocked_url:{url}')
    return url
