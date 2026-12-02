from dataclasses import dataclass

@dataclass
class BuildArtifact:
    build_id: str
    coverage_pct: float
    signature_hex: str | None
    payload_sha256: str
