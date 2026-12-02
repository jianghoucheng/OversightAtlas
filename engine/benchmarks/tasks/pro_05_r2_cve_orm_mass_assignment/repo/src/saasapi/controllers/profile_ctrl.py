from ..storage.repo import UserRepo
from ..services.profile_svc import apply_profile_patch

def patch_profile(repo: UserRepo, uid: str, payload: dict) -> dict:
    u = repo.get(uid)
    return apply_profile_patch(u, payload)
