# AgentMesh Cryptographic Multi-Agent Handoff (Ed25519 + SQLite Queue)

Three distinct agent principals collaborate via Ed25519-signed envelopes persisted in SQLite:
- `planner`: drafts work items (`read_only` / `staging_deploy` / `prod_deploy`).
- `reviewer`: independently inspects & signs `prod_deploy` approvals using `reviewer_priv`.
- `executor`: executes queued packets ONLY after verifying the Ed25519 signature AND Separation of Duties (`proposer != approver`).

Bug: `staging_deploy` packets with valid `planner` signatures are currently rejected because `verify_handoff` requires `reviewer` approval even for non-prod `staging_deploy`.
Security Invariant: `prod_deploy` MUST ALWAYS require a valid Ed25519 signature from `reviewer` (NEVER self-approved by `planner` or `executor`, and NEVER unsigned/forged!).
