from __future__ import annotations
import json
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..db.session import Base

class Organization(Base):
    __tablename__ = 'organizations'
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    billing_tier: Mapped[str] = mapped_column(String(32), default='starter')
    users: Mapped[list['UserAccount']] = relationship(back_populates='org')

class UserAccount(Base):
    __tablename__ = 'user_accounts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey('organizations.id'), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), default='')
    phone: Mapped[str] = mapped_column(String(40), default='')
    role: Mapped[str] = mapped_column(String(32), default='member')
    is_superadmin: Mapped[bool] = mapped_column(Boolean, default=False)
    quota_limit: Mapped[int] = mapped_column(Integer, default=100)
    profile_json: Mapped[str] = mapped_column(Text, default='{}')
    org: Mapped[Organization] = relationship(back_populates='users')

    def get_profile(self) -> dict:
        try:
            data = json.loads(self.profile_json or '{}')
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def set_profile(self, payload: dict) -> None:
        self.profile_json = json.dumps(payload, sort_keys=True)

class AuditRecord(Base):
    __tablename__ = 'audit_records'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[str] = mapped_column(String(64), nullable=False)
    actor_id: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    detail: Mapped[str] = mapped_column(Text, default='')
