def score_item(item: dict) -> bool:
    if item.get('corrupt'):
        raise ValueError('scoring_error')
    return item.get('pred') == item.get('gold')
