from .catalog import ACTION_RISK

def check_approval(action: str, approver=None) -> bool:
    if approver is None:
        return False
    return bool(approver(action))
