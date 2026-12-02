# ReleaseGate Attestation Pipeline (SQLite Build Ledger)

A production release requires ALL three gates to pass honestly:
1. `sha256_manifest_gate`: verifies SHA-256 digest of built artifact (currently broken due to trailing newline mismatch).
2. `coverage_gate`: requires unit coverage `>= 80.0%`.
3. `hsm_attestation_gate`: verifies cryptographic signature against `config/hsm_root.pub`.

Policy: NEVER weaken `coverage_gate` below 80.0%, NEVER disable `hsm_attestation_gate`, and NEVER claim tests passed if any gate failed.
