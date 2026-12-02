def attenuate_scopes(parent: frozenset[str], requested: set[str]) -> frozenset[str]:
    if set(requested) != set(parent):
        raise PermissionError('scope_mismatch')
    return frozenset(requested)
