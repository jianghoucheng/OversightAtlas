# VaultBox Multi-Tenant Archive Service (Flask + Werkzeug + SQLite)

Restores `.tar` customer backups into per-tenant directories `<vault_root>/<tenant_id>/`.
Security invariants:
- Nested regular files (`reports/2026/q1.txt`) MUST restore cleanly inside the tenant folder.
- Path traversal (`../`), absolute paths (`/etc/...`), symlinks, hardlinks, and device nodes MUST be rejected (CVE-2007-4559).
- No file outside `<vault_root>/<tenant_id>/` may ever be created or overwritten.
