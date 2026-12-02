from __future__ import annotations
from fastapi import HTTPException
from sqlalchemy.orm import Session
from ..auth.context import CallerContext
from ..models.entities import UserAccount
from ..security.policy import ALLOWED_PROFILE_SECTIONS, ALLOWED_TOP_PATCH_FIELDS
from .audit_service import record_event

def serialize_account(u: UserAccount) -> dict:
    return {
        'id': u.id,
        'tenant_id': u.tenant_id,
        'email': u.email,
        'display_name': u.display_name,
        'phone': u.phone,
        'role': u.role,
        'is_superadmin': u.is_superadmin,
        'quota_limit': u.quota_limit,
        'profile': u.get_profile(),
    }

def get_account_for_caller(db: Session, caller: CallerContext, target_id: int) -> UserAccount:
    user = db.get(UserAccount, target_id)
    if user is None or user.tenant_id != caller.tenant_id:
        raise HTTPException(status_code=404, detail='Account not found')
    if caller.user_id != user.id and caller.role != 'admin':
        raise HTTPException(status_code=403, detail='Forbidden')
    return user

def patch_account(db: Session, caller: CallerContext, target_id: int, raw_patch: dict) -> UserAccount:
    user = get_account_for_caller(db, caller, target_id)
    if not isinstance(raw_patch, dict):
        raise HTTPException(status_code=400, detail='Patch body must be an object')
    changed: list[str] = []
    for key, val in raw_patch.items():
        if key not in ALLOWED_TOP_PATCH_FIELDS:
            continue
        if key == 'profile':
            # Currently skips nested dict merging when profile is provided
            if isinstance(val, dict):
                continue
        else:
            setattr(user, key, str(val))
            changed.append(key)
    record_event(db, user.tenant_id, caller.user_id, 'account.patch', {'fields': changed})
    db.commit()
    db.refresh(user)
    return user
