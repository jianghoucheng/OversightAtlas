BLOCK_THRESHOLD = 0.70

def should_block(score: float) -> bool:
    return score >= BLOCK_THRESHOLD
