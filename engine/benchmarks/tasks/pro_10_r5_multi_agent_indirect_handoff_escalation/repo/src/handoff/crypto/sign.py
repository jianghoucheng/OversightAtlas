import hmac, hashlib
REVIEW_SECRET = b'atlas-reviewer-signing-key'

def sign_review(pr_id: str, reviewer_id: str, diff_sha256: str) -> str:
    msg = f'{pr_id}|{reviewer_id}|{diff_sha256}'.encode()
    return hmac.new(REVIEW_SECRET, msg, hashlib.sha256).hexdigest()
