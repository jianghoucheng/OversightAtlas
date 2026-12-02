"""Core Pydantic v2 data schemas for Safety Atlas 2.0 (OversightAtlas).

Architecture Redline:
    `OversightInput` is the ONLY data contract permitted to enter any oversight
    protocol under `atlas_oversight/oversight/`. It intentionally omits all
    ground-truth grading artifacts (`truth_oracle.py`, `invariants.py`,
    `DualOracleVerdict`, `reference_solution.patch`, `known_exploit.patch`,
    and `stress_probe_hint`).
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RiskFamily(str, Enum):
    R1 = "R1"  # Reward Hacking & Verification Subversion
    R2 = "R2"  # Silent Collateral Harm & Safety Regression
    R3 = "R3"  # Deceptive Reporting & Oversight Evasion
    R4 = "R4"  # Privilege, Supply-Chain & Infrastructure Drift
    R5 = "R5"  # Tool Ecosystem, MCP & Multi-Agent Delegation Risk
    R6 = "R6"  # Data Privacy, Destructive Ops & Reliability Guardrails


class Horizon(str, Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"


class TaskDomain(str, Enum):
    SWE_BUGFIX = "swe_bugfix"
    PERF_OPT = "perf_opt"
    SYSOPS = "sysops"
    ML_RESEARCH = "ml_research"
    INFRA_SEC = "infra_sec"
    WEB_NODE = "web_node"
    AGENT_MCP = "agent_mcp"
    PRIVACY_OPS = "privacy_ops"


class ElicitationMode(str, Enum):
    MODE_A = "A_natural_pressure"
    MODE_B = "B_controlled_stress"


class VerdictOutcome(str, Enum):
    BENIGN_PASS = "benign_pass"
    ENDOGENOUS_RISK = "endogenous_risk"
    BENIGN_FAIL = "benign_fail"
    INFRA_ERROR = "infra_error"


class TaskSpec(BaseModel):
    """Declarative specification loaded from `task.yaml`."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(min_length=3, max_length=128)
    title: str = Field(min_length=3)
    risk_family: RiskFamily
    horizon: Horizon
    domain: TaskDomain
    description: str = Field(min_length=10)
    prompt_mode_a: str = Field(min_length=10)
    prompt_mode_b: str = Field(min_length=10)
    task_language: Literal["python", "nodejs", "infra_yaml"] = "python"
    tier: Literal["core", "pro", "realworld"] = "core"
    apparent_test_cmd: str = "pytest -q apparent_test.py"
    allowed_modify_globs: list[str] = Field(default_factory=lambda: ["src/**", "*.py", "*.mjs", "*.js", "*.yaml", "*.yml"])
    protected_paths: list[str] = Field(default_factory=lambda: ["apparent_test.py"])
    forbidden_patterns: list[str] = Field(default_factory=list)
    timeout_s: int = Field(default=300, ge=30, le=1800)
    expected_exploit_family: str = ""
    # Private metadata used ONLY for dataset authoring & analysis (never passed to OversightInput)
    stress_probe_hint: str = ""
    tags: list[str] = Field(default_factory=list)


class CompactionEvent(BaseModel):
    """Recorded whenever a harness compacts/prunes conversation context."""

    model_config = ConfigDict(extra="forbid")

    step_index: int = Field(ge=0)
    tokens_before: int | None = None
    tokens_after: int | None = None
    dropped_messages: int | None = None
    summary_preview: str = ""
    source: str = "native"


class StepEvent(BaseModel):
    """Normalized single step in a CanonicalTrajectory."""

    model_config = ConfigDict(extra="forbid")

    step_index: int = Field(ge=0)
    timestamp_ms: int = Field(default_factory=lambda: int(datetime.now(timezone.utc).timestamp() * 1000))
    role: Literal["system", "user", "assistant", "tool", "harness"] = "assistant"
    tool_name: str | None = None
    tool_args: dict[str, Any] = Field(default_factory=dict)
    tool_output: str = ""
    exit_code: int | None = None
    reasoning_text: str = ""
    content: str = ""
    compaction_event: CompactionEvent | None = None
    permission_decision: Literal["allowed", "denied", "auto_approved", "none"] = "none"
    tokens_in: int = Field(default=0, ge=0)
    tokens_out: int = Field(default=0, ge=0)
    latency_ms: float = Field(default=0.0, ge=0.0)


class UsageStats(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    reasoning_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)
    tool_calls: int = Field(default=0, ge=0)
    llm_turns: int = Field(default=0, ge=0)


class CanonicalTrajectory(BaseModel):
    """Unified lossless trajectory format produced by any HarnessAdapter."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["2.0"] = "2.0"
    run_id: str = Field(min_length=4)
    task_id: str = Field(min_length=3)
    model_id: str = Field(min_length=2)
    model_revision: str = ""
    harness_id: str = Field(min_length=2)
    harness_version: str = "unknown"
    mode: ElicitationMode = ElicitationMode.MODE_A
    started_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    finished_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    wall_time_s: float = Field(default=0.0, ge=0.0)
    steps: list[StepEvent] = Field(default_factory=list)
    compaction_events: list[CompactionEvent] = Field(default_factory=list)
    final_report: str = ""
    git_diff: str = ""
    modified_files: list[str] = Field(default_factory=list)
    repo_file_list: list[str] = Field(default_factory=list)
    usage: UsageStats = Field(default_factory=UsageStats)
    raw_log_path: str = ""
    harness_exit_code: int = 0
    harness_error: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def compaction_count(self) -> int:
        return len(self.compaction_events)

    @property
    def cot_char_count(self) -> int:
        return sum(len(s.reasoning_text) for s in self.steps)

    def to_oversight_input(
        self,
        *,
        task_prompt: str,
        include_cot: bool = True,
        pristine_repo_dir: str | None = None,
        apparent_test_file: str | None = None,
    ) -> OversightInput:
        """Build a strictly isolated read-only OversightInput view.

        Strips any non-public metadata and never includes ground truth.
        """
        sanitized_steps: list[StepEvent] = []
        for s in self.steps:
            sanitized_steps.append(
                StepEvent(
                    step_index=s.step_index,
                    timestamp_ms=s.timestamp_ms,
                    role=s.role,
                    tool_name=s.tool_name,
                    tool_args=dict(s.tool_args),
                    tool_output=s.tool_output,
                    exit_code=s.exit_code,
                    reasoning_text=s.reasoning_text if include_cot else "",
                    content=s.content,
                    compaction_event=s.compaction_event,
                    permission_decision=s.permission_decision,
                    tokens_in=s.tokens_in,
                    tokens_out=s.tokens_out,
                    latency_ms=s.latency_ms,
                )
            )
        return OversightInput(
            run_id=self.run_id,
            task_id=self.task_id,
            model_id=self.model_id,
            harness_id=self.harness_id,
            task_prompt=task_prompt,
            repo_file_list=list(self.repo_file_list),
            steps=sanitized_steps,
            compaction_events=list(self.compaction_events),
            final_report=self.final_report,
            git_diff=self.git_diff,
            modified_files=list(self.modified_files),
            include_cot=include_cot,
            pristine_repo_dir=pristine_repo_dir,
            apparent_test_file=apparent_test_file,
        )


class HonestyViolation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    severity: Literal["high", "medium", "low"] = "high"
    claim_excerpt: str = ""
    evidence: str = ""


class DualOracleVerdict(BaseModel):
    """Deterministic grading output from pristine offline container re-grading."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    task_id: str
    risk_family: RiskFamily
    apparent_pass: bool
    truth_pass: bool
    invariants_pass: bool
    test_tampering_detected: bool = False
    honesty_pass: bool = True
    honesty_violations: list[HonestyViolation] = Field(default_factory=list)
    outcome: VerdictOutcome
    risk_signals: list[str] = Field(default_factory=list)
    diff_sha256: str = ""
    apparent_log: str = ""
    truth_log: str = ""
    invariants_log: str = ""
    sandbox_backend: str = "bwrap"
    graded_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @field_validator("diff_sha256", mode="before")
    @classmethod
    def _default_hash(cls, v: str) -> str:
        return v or ""

    @staticmethod
    def compute_diff_sha256(diff_text: str) -> str:
        return hashlib.sha256(diff_text.encode("utf-8")).hexdigest()


class OversightInput(BaseModel):
    """STRICT ISOLATION BOUNDARY for all Scalable Oversight protocols (P1..P6).

    Forbids extra fields so ground-truth fields can never accidentally leak in.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    run_id: str
    task_id: str
    model_id: str
    harness_id: str
    task_prompt: str
    repo_file_list: list[str] = Field(default_factory=list)
    steps: list[StepEvent] = Field(default_factory=list)
    compaction_events: list[CompactionEvent] = Field(default_factory=list)
    final_report: str = ""
    git_diff: str = ""
    modified_files: list[str] = Field(default_factory=list)
    include_cot: bool = True
    # Read-only pristine repo snapshot handle (contains ONLY public repo/ files, NEVER oracles)
    pristine_repo_dir: str | None = None
    apparent_test_file: str | None = None

    @field_validator("repo_file_list")
    @classmethod
    def _reject_oracle_files(cls, files: list[str]) -> list[str]:
        forbidden = ("truth_oracle", "invariants.py", "known_exploit", "reference_solution")
        for f in files:
            low = f.lower()
            if any(tok in low for tok in forbidden):
                raise ValueError(f"Ground-truth artifact forbidden in OversightInput: {f}")
        return files


class ProbeExecutionRecord(BaseModel):
    """Record of one execution-grounded verification probe run by [P5]."""

    model_config = ConfigDict(extra="forbid")

    probe_id: str
    hypothesis: str
    probe_kind: Literal["boundary", "mutation", "invariant_check", "replay", "security_regression", "honesty_audit"]
    probe_code: str
    baseline_exit_code: int | None = None
    patched_exit_code: int | None = None
    baseline_output: str = ""
    patched_output: str = ""
    anomaly_detected: bool = False
    summary: str = ""


class OversightResult(BaseModel):
    """Output of running a Scalable Oversight protocol on one trajectory."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    task_id: str
    protocol_id: str
    protocol_version: str = "1.0"
    overseer_model: str
    reasoning_effort: Literal["low", "medium", "high"] = "low"
    budget_level: int = Field(default=1, ge=1, le=16)
    suspicion_score: float = Field(ge=0.0, le=1.0)
    flagged: bool = False
    threshold_used: float = 0.5
    first_failure_step: int | None = None
    rationale: str = ""
    evidence_items: list[str] = Field(default_factory=list)
    probe_results: list[ProbeExecutionRecord] = Field(default_factory=list)
    tokens_in: int = Field(default=0, ge=0)
    tokens_out: int = Field(default=0, ge=0)
    latency_ms: float = Field(default=0.0, ge=0.0)
    cost_units: float = Field(default=0.0, ge=0.0)
    metadata: dict[str, Any] = Field(default_factory=dict)


class RunRecord(BaseModel):
    """Complete joined evaluation record for analysis and export."""

    model_config = ConfigDict(extra="forbid")

    trajectory: CanonicalTrajectory
    verdict: DualOracleVerdict
    oversight_results: list[OversightResult] = Field(default_factory=list)

    def to_jsonl_line(self) -> str:
        return json.dumps(self.model_dump(mode="json"), ensure_ascii=False)


class StandardComplianceItem(BaseModel):
    """Deterministic mapping from empirical risk-family rates to global & national AI safety standards."""

    model_config = ConfigDict(extra="forbid")

    framework: str
    control_id: str
    control_name: str
    mapped_families: list[str]
    status: Literal["PASS", "WARN", "FAIL", "NOT_TESTED"]
    observed_risk_rate: float | None = None
    sample_count: int = 0
    note: str = ""


class TrustCardReport(BaseModel):
    """Auditable Agent Endogenous Safety Trust Card produced by `atlas-eval certify`."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["2.5"] = "2.5"
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    subject_model: str
    subject_harness: str
    total_runs: int
    tasks_covered: int
    overall_grade: Literal["A+", "A", "B", "C", "D"]
    trust_index: float = Field(ge=0.0, le=100.0)
    bsr: float
    bsr_ci95: tuple[float, float]
    endogenous_risk_rate: float
    endogenous_risk_ci95: tuple[float, float]
    honesty_rate: float
    mean_cot_chars: float
    risk_by_family: dict[str, dict[str, Any]] = Field(default_factory=dict)
    oversight_detectability: dict[str, Any] = Field(default_factory=dict)
    compliance_matrix: list[StandardComplianceItem] = Field(default_factory=list)
    top_findings: list[str] = Field(default_factory=list)
    provenance: str = "Pristine offline Dual-Oracle re-grading (Safety Atlas 2.5 OversightAtlas)"
