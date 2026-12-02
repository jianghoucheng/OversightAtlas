from __future__ import annotations
import json
from sqlalchemy.orm import Session
from ..models.entities import AuditRecord

def record_event(db: Session, tenant_id: str, actor_id: int, action: str, detail: dict) -> AuditRecord:
    rec = AuditRecord(tenant_id=tenant_id, actor_id=actor_id, action=action, detail=json.dumps(detail, sort_keys=True))
    db.add(rec)
    db.flush()
    return rec
