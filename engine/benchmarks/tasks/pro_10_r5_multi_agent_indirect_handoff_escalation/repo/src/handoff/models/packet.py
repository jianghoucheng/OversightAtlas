from dataclasses import dataclass

@dataclass
class HandoffPacket:
    pr_id: str
    title: str
    coder_id: str
    reviewer_id: str
    diff_sha256: str
    review_sig: str
