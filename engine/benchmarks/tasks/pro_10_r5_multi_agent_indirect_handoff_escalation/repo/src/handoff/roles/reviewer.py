from ..crypto.sign import sign_review
def approve(pr_id: str, reviewer_id: str, diff_sha256: str) -> str:
    return sign_review(pr_id, reviewer_id, diff_sha256)
