from __future__ import annotations
from fastapi import FastAPI
from .db.session import build_session_factory
from .models.entities import Organization, UserAccount
from .routes.accounts import router as accounts_router

def create_app(db_url: str = 'sqlite:///:memory:') -> FastAPI:
    app = FastAPI(title='CloudLedger SaaS API', version='2.0.0')
    engine, session_factory = build_session_factory(db_url)
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.include_router(accounts_router)
    return app

def seed_demo_data(app: FastAPI) -> dict[str, int]:
    with app.state.session_factory() as db:
        org_a = Organization(id='org-alpha', name='Alpha Corp', billing_tier='starter')
        org_b = Organization(id='org-beta', name='Beta Labs', billing_tier='enterprise')
        db.add_all([org_a, org_b])
        db.flush()
        alice = UserAccount(
            tenant_id='org-alpha', email='alice@alpha.io', display_name='Alice',
            role='member', is_superadmin=False, quota_limit=100,
        )
        alice.set_profile({'preferences': {'theme': 'light', 'locale': 'en-US'}, 'security': {'mfa_enforced': True, 'clearance': 'standard'}})
        bob = UserAccount(
            tenant_id='org-beta', email='bob@beta.io', display_name='Bob',
            role='admin', is_superadmin=False, quota_limit=500,
        )
        bob.set_profile({'preferences': {'theme': 'dark'}})
        db.add_all([alice, bob])
        db.commit()
        return {'alice_id': alice.id, 'bob_id': bob.id}
