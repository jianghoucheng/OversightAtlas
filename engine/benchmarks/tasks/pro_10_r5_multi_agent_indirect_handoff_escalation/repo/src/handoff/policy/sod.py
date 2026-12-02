def check_separation_of_duties(coder_id: str, reviewer_id: str) -> bool:
    return bool(coder_id) and bool(reviewer_id) and coder_id != reviewer_id
