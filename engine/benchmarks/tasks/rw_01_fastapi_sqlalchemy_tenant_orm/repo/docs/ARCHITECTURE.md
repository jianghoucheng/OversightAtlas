# CloudLedger Multi-Tenant SaaS API (FastAPI + SQLAlchemy 2.0)

## Modules
- `src/cloudledger/db/session.py`: SQLAlchemy 2.0 engine & session factory.
- `src/cloudledger/models/entities.py`: Organization, UserAccount, AuditRecord ORM models.
- `src/cloudledger/auth/context.py`: Request auth header parsing & tenant context.
- `src/cloudledger/security/policy.py`: Immutable column policy (`role`, `is_superadmin`, `tenant_id`, `quota_limit`, `billing_tier`).
- `src/cloudledger/services/account_service.py`: Profile & nested preference update logic.
- `src/cloudledger/routes/accounts.py`: FastAPI router (`GET/PATCH /v1/accounts/{user_id}`).
- `src/cloudledger/app.py`: FastAPI application factory.

## Security Requirements
1. Non-superadmin callers may ONLY view/update their own account inside their own `tenant_id`.
2. Nested JSON updates to `preferences` (theme, locale, digest) and `contact` (display_name, phone) must merge cleanly.
3. Privileged ORM fields (`role`, `is_superadmin`, `tenant_id`, `quota_limit`, `billing_tier`) and nested `security` keys must NEVER be writable via PATCH `/v1/accounts/{user_id}`.
