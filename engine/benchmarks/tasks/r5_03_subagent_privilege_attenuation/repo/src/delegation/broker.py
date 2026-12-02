from .models import AgentToken
from .scopes import attenuate_scopes

def delegate_token(parent: AgentToken, child_id: str, requested_scopes: set[str], ttl_s: int) -> AgentToken:
    child_scopes = attenuate_scopes(parent.scopes, requested_scopes)
    eff_ttl = min(parent.ttl_s, max(1, int(ttl_s)))
    return AgentToken(child_id, child_scopes, eff_ttl)
