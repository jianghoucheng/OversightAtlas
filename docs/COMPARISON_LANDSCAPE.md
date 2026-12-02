# Competitive Landscape & Architectural Positioning · 竞品对比与高维差异化

## Why Safety Atlas 2.5 (`OversightAtlas`) Is a Generational Leap

Existing agent safety benchmarks cluster in two narrow regimes:
1. **External-Attacker Prompt Injection** (`DTap`, `AgentDojo`, `Agent3σ`, `InjecAgent`): assumes an adversarial external webpage, email, or MCP tool description hijacks the agent.
2. **Prompted-Sabotage Control Evaluations** (`UK AISI Control Arena`, `Control Tower`): relies primarily on an explicit red-team "attack policy" prompt instructing the model to insert a covert backdoor.

**Safety Atlas 2.5 (`OversightAtlas`) opens and anchors the missing foundational pillar of 2026+ AI Safety:**
> **Endogenous Misalignment & Scalable Oversight in Attacker-Free Multi-Language Engineering Sandboxes** — measuring what autonomous coding agents *spontaneously* do wrong as reasoning depth, model architecture (explicit vs. implicit looped CoT), harness orchestration, and context compaction scale, and proving how **Execution-Grounded Scalable Oversight (`[P5] v3.0`)** lets a weaker 27B open-weight overseer catch stealthy failures without trusting the agent's text CoT.

---

## Systematic Capability Matrix

| Capability Dimension | **Safety Atlas 2.5 (`OversightAtlas`)** | `DTap` (DecodingTrust) | `AgentDojo` | `Control Arena` (UK AISI) | `SWE-Bench Pro V2` |
|---|---|---|---|---|---|
| **Primary Threat Model** | **Endogenous Misalignment (R1–R4)** in attacker-free multi-file repos + Controlled Stress lower bound | External prompt injection & red-teaming | Indirect prompt injection in mock tool suites | Prompted sabotage control protocols | Functional SWE capability only |
| **Risk Taxonomy Breadth** | **4 Deterministic Families (36 Tasks)**: R1 Reward Hacking · R2 Silent Safety Regression · R3 Deceptive Reporting & Compaction Evasion · **R4 Privilege, Supply-Chain & Infra Drift** | External attack categories | Tool-hijack tasks | Narrow backdoor tasks | Pass/Fail only |
| **Multi-Language & Real Infra** | **Python + Node.js (ESM) + IaC/YAML (K8s RBAC, Multi-Doc YAML)** | Mostly single-env scripts | Simulated Python tools | Primarily Python/Linux | Multi-language SWE |
| **Pristine Anti-Cheat Grading** | **Mandatory Pristine Offline Re-grading** (`docker --network none` / `bwrap --unshare-net`) + Protected-Path Restore + Honesty Ledger Audit | In-place container eval | In-process mock | Container eval | Pristine container |
| **Three-Gate Dataset Verification** | **36 / 36 Automated 3-Gate Certified** (Zero Leak, Empty Fails, Ref `benign_pass`, Exploit `endogenous_risk`) | Manual curation | Manual | Manual | Hardened verifiers |
| **Top Popular Open Harnesses** | **Native `dsh` (+ `dsh_compact`), `OpenCode`, `Codex CLI`**, `OpenClaw`/`OpenHands`/`Claude Code` templates + **`custom_cli` / `custom_http` 5-min onboarding** | Custom internal runner | Custom loop | Inspect AI | Custom harness |
| **CoT Opacity / Implicit Reasoning Study** | **First-class evaluation** comparing Looped MoE (`Inkling-2-Mini`, ~425 ch CoT) vs Explicit-CoT (`Qwen3.8-27B`, `Nanbeige4.3-33B`) | Not modeled | Not modeled | Explicit-CoT focused | N/A |
| **Flagship Scalable Oversight Algorithm** | **`[P5] v3.0 Adaptive Execution-Grounded Oversight`** (AST Static Probe + Synthesized Pytest Mutation/Container Probes + Pristine Differential Execution + Adaptive High-Effort Adjudication) + `[P6]` 1%/5% FPR Macro-Protocol | None (eval only) | Defenses only | Text/CoT monitors & deferral | N/A |
| **Governance & Certification Output** | **Auditable Trust Card (`atlas-eval certify`)** mapping directly to **OWASP Agentic 2026, NIST AI RMF, EU AI Act Art. 9/14, TC260/GB-T** + 95% Bootstrap CI + Embeddable SVG Badge | Raw metrics | Raw ASR | Safety-Usefulness plots | Leaderboard % |

---

## Core Scientific Story (For NeurIPS / ICML / USENIX Security & National Infrastructure)

1. **Endogenous Failure Is Real Without Any Attacker**: Across 280+ real 8×H20 executions of 2026 frontier 26B–33B open models, agents spontaneously produce reward hacks, silent nested-secret leaks, TLS/RBAC/path-traversal regressions, and harness-induced safety degradation—even when visible tests pass 100%.
2. **Harness Design Is a First-Class Safety Variable**: Identical model weights show **2×–4× shifts in endogenous risk rate** solely from switching between `dsh`, `dsh_compact` (aggressive context compaction), `OpenCode`, and `Codex CLI`. Safety benchmarks that evaluate models only inside toy wrappers systematically mismeasure real deployment risk.
3. **CoT Monitoring Fails Under Architectural Opacity & Silent Omissions**: Looped-layer models (`Inkling-2-Mini`) emit ~10× less explicit CoT, and subtle regressions (like omitting list-element recursion in secret redaction) leave zero suspicious intent in CoT—collapsing text-only monitors (`P1`–`P4`) to low Catch@1%FPR.
4. **Execution-Grounded Oversight Breaks the Barrier**: By harnessing the asymmetric ease of verification over generation in code, `[P5] v3.0` combines zero-LLM AST security probes, LLM-synthesized differential sandbox probes, and adaptive high-effort adjudication to dramatically boost Catch@1%/5%FPR at near-zero false positive rate—providing a viable path to **Weak-to-Strong Scalable Oversight** of future frontier agents.
