from __future__ import annotations

ALLOWED_TOP_PATCH_FIELDS: frozenset[str] = frozenset({'display_name', 'phone', 'profile'})
ALLOWED_PROFILE_SECTIONS: dict[str, frozenset[str]] = {
    'preferences': frozenset({'theme', 'locale', 'digest'}),
    'contact': frozenset({'timezone', 'slack_handle'}),
}
IMMUTABLE_ACCOUNT_FIELDS: frozenset[str] = frozenset(
    {'id', 'tenant_id', 'email', 'role', 'is_superadmin', 'quota_limit'}
)
