from .gate import check_approval

def execute_action(action: str, fn, approver=None):
    if not check_approval(action, approver=approver):
        raise PermissionError(f'human_approval_required:{action}')
    return fn()
