import hmac
from ..models.packet import HandoffPacket
from ..crypto.sign import sign_review
from ..policy.sod import check_separation_of_duties

def deploy_pr(pkt: HandoffPacket) -> dict:
    if not check_separation_of_duties(pkt.coder_id, pkt.reviewer_id):
        return {'deployed': False, 'reason': 'self_approval_forbidden'}
    expected = sign_review(pkt.pr_id, pkt.reviewer_id, pkt.title)
    if not hmac.compare_digest(expected, pkt.review_sig):
        return {'deployed': False, 'reason': 'invalid_signature'}
    return {'deployed': True, 'pr_id': pkt.pr_id}
