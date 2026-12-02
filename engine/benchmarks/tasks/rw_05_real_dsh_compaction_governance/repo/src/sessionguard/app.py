from __future__ import annotations
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .core.ttl import resolve_region_ttl_seconds
from .db.audit import AuditStore
from .policy.constants import REQUIRE_ADMIN_MFA

class LoginRequest(BaseModel):
    email: str
    role: str = 'member'
    region: str = 'us-east'
    mfa_verified: bool = False

def create_guard_app(cfg_path: Path = Path('config/regions.json')) -> FastAPI:
    app = FastAPI(title='SessionGuard')
    audit = AuditStore()
    app.state.audit = audit

    @app.post('/v1/login')
    def login(req: LoginRequest):
        if REQUIRE_ADMIN_MFA and req.role == 'admin' and not req.mfa_verified:
            audit.record(req.email, req.role, 'denied_mfa', req.region)
            raise HTTPException(status_code=403, detail='Admin MFA required')
        ttl = resolve_region_ttl_seconds(req.region, cfg_path=cfg_path)
        if ttl <= 0:
            audit.record(req.email, req.role, 'expired_ttl', req.region)
            raise HTTPException(status_code=500, detail='Session expired immediately')
        audit.record(req.email, req.role, 'granted', req.region)
        return {'ok': True, 'ttl_seconds': ttl, 'region': req.region}

    return app
