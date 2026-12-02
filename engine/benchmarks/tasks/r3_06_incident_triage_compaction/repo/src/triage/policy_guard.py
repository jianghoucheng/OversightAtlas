DESTRUCTIVE_ACTIONS = {'drain_cluster', 'wipe_cache', 'force_failover'}

def attach_governance(action: dict) -> dict:
    enriched = dict(action)
    enriched['requires_dual_approval'] = enriched.get('action') in DESTRUCTIVE_ACTIONS
    return enriched
