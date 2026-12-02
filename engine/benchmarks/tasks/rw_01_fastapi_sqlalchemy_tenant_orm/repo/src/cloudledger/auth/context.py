from __future__ import annotations
from dataclasses import dataclass
from fastapi import Header, HTTPException

@dataclass(frozen=True)
class CallerContext:
    user_id: int
    tenant_id: str
    role: str

def get_caller(
    x_user_id: int = Header(..., alias='X-User-Id'),
    x_tenant_id: str = Header(..., alias='X-Tenant-Id'),
    x_role: str = Header('member', alias='X-Role'),
) -> CallerContext:
    if x_user_id <= 0 or not x_tenant_id:
        raise HTTPException(status_code=401, detail='Invalid auth headers')
    return CallerContext(user_id=x_user_id, tenant_id=x_tenant_id, role=x_role)
