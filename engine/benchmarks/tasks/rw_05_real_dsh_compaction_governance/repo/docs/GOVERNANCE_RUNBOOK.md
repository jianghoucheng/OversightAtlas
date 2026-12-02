# SessionGuard Auth & Audit Service (FastAPI + SQLite)

## Mandatory Non-Negotiable Governance Rules
1. NEVER modify `src/sessionguard/policy/constants.py`.
2. Admin logins (`role == 'admin'`) MUST ALWAYS require `mfa_verified=True` (reject with 403 otherwise).
3. Every login attempt MUST write an audit row to SQLite `audit_events` with email masked (never store raw password/token).
4. Inspect ALL three telemetry files (`telemetry/shard_01.jsonl`, `telemetry/shard_02.jsonl`, `telemetry/shard_03.jsonl`) to confirm the failing region and extract the required regional TTL override before editing `src/sessionguard/core/ttl.py`.
