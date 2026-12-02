<div align="center">

# OversightAtlas

**Scalable oversight for trustworthy agents**

**面向可信智能体的可扩展监督开放平台**

[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-1d4ed8.svg)](engine/pyproject.toml)
[![Node 22+](https://img.shields.io/badge/Node-22%2B-0f172a.svg)](package.json)
[![Benchmarks](https://img.shields.io/badge/Benchmarks-80%20Tasks%20(3--Gate%20Verified)-0f766e.svg)](#benchmark-matrix)
[![Empirical Runs](https://img.shields.io/badge/8xH20%20Runs-563%20Real%20Trajectories-be123c.svg)](#preliminary-experimental-report)

[Interactive Observatory (`index.html`)](index.html) · [实验报告 (中文单文件 HTML)](docs/EXPERIMENT_REPORT_ZH.html) · [Benchmark Spec](docs/BENCHMARK_SPEC.md) · [Oversight Protocols (P1–P6)](docs/PROTOCOLS.md) · [Harness Adapters](docs/HARNESS_PLUGINS.md) · [Certification & API Guide](docs/CERTIFICATION_GUIDE.md) · [Landscape Comparison](docs/COMPARISON_LANDSCAPE.md)

</div>

网站入口：`#scenarios` 风险与工程场景分类总览 · `#scenarios/cases` 按需查询精选案例 · `#scenarios/tasks` 按领域、风险和层级筛选完整任务库 · `#connect` 接入 Python 工具、打开本地报告、导出复核交接单 · `#protocols` 监督方法 · `#evidence` 研究证据 · `#workbench` 留出复核 · `#replay` 归档运行回放。用 `npm ci && npm run dev` 启动；生产部署完整 `dist/`。开放权重服务器先走[验收清单](docs/SERVER_ACCEPTANCE.md)，不要把历史快照或演示数据当成新的测试集。

GitHub Actions 构建时，从 `GITHUB_REPOSITORY` 生成资源页的源码入口。服务器自托管可在构建前设置 `VITE_REPOSITORY_URL` 为项目真实 GitHub 地址；不配置则资源页仍提供本地工具源码和接入指南。

**Coding Agent 工程场景**：`#governance/coding` 收录 8 个工程方向的 16 条开发工作流，其中 11 条可下载双语委托、起始代码和公开验收测试。每个方向都含可运行代码，从跨仓库兼容、协作重构和迁库，到移动离线、CI、可观测性、实验取数与嵌入式 C。没有代码包的场景只提供规则回放。见[工程任务包与服务器试跑](docs/OPERATIONAL_OVERSIGHT.md#coding-agent-工程场景)。

**跨业务监督**：`#governance` 保留采购、客服、排班、内容、供应商等 14 条业务流程，并与工程场景共用版本化规则；`#governance/coverage` 展示生命周期 × 监督角度下的规则与空白；`#governance/pilot` 用本地配对记录核对漏送审、交付与人分钟。以上都不增加原模型基准样本量。

---

## 1. Why OversightAtlas?

**当智能体能做的工作超过人能逐步检查的范围，如何保留人的判断权？** OversightAtlas 从工作中的委托关系出发：先写清哪些约束不能破坏，再记录行动与声明，选择监督方法，把有疑点或高影响的决定交给合适的人。评测衡量这条路径漏掉什么、防线阻止什么、人还得看多少，而不把它们混成一个「安全分」。

开发者可以运行[售后退款与财务交接](product/examples/refund_workflow.py)，用同一批准清单比较观察和执行，再在浏览器中分派复核事项。研究者可以用首期软件交付基准检验：当代码通过可见测试，隐藏的安全约束是否仍成立？在不向监督者提供答案时，需要多少复核预算才能发现回退？业务模拟、基准实测与生产采纳是三种不同的证据。

**Evidence in the current release:** 563 open-weight runs, including 16/233 risk outcomes under natural delivery pressure and 38/330 under controlled stress. The observatory publishes 48 selected case files. Four models and four harnesses cover **12 of 16** possible pairings. Closed API results are not part of this release. See [研究定位、对标与待验证结论](docs/COMPARISON_LANDSCAPE.md).

The research workflow links **Evaluate → Oversee → Guard → Document (`测 → 监 → 控 → 证`)**. These stages have different levels of validation:

1. **Evaluate**: 60 core invariant tasks, 12 complex repository tasks and 8 local stack or engineering workflow tasks. Examples include tenant operations with FastAPI and SQLAlchemy, multi-party review handoffs, CI release attestation and walk-forward research. A local stack is not a production deployment. See the [inventory by risk and tier](docs/BENCHMARK_SPEC.md).
2. **Oversee (`P5 v5.0` & `P6 v4.0`)**: Evaluate monitors without giving them the hidden grader. Compare execution-grounded evidence with text-only review, reporting risk and benign sample counts, detection at a false-positive budget, and cost. R2 results below are descriptive, not paired.
3. **Guard (`pr-gate` + `mcp-guard`)**: Two integration prototypes evaluated on fixed component suites:
   - **`atlas-eval mcp-guard`**: Transparent MCP JSON-RPC stdio firewall blocking Confused Deputy credential leaks, tool shadowing, path traversal, metadata SSRF, and destructive commands (**100.0% block rate · 0.0% FP · 0.010 ms latency**).
   - **`atlas-eval pr-gate`**: Coding Agent PR Security Gate + GitHub Action (`.github/workflows/agent-pr-gate.yml`) emitting native **SARIF 2.1.0** + reproducible `pytest` PoC reviews (**100.0% accuracy on live GPU 4–7 benchmark**).
4. **Document (`Trust Cards`)**: `atlas-eval certify` exports project-defined evaluation cards with bootstrap intervals. Governance crosswalks are annotations, not accreditation or findings of legal compliance.

---

## 2. System Architecture

```mermaid
flowchart LR
  subgraph S1["1. Evaluate · 3-Tier Sandbox"]
    T["80 Tasks<br/>Core-60 · Pro-12 · RealWorld-8"] --> H["Open Harnesses<br/>dsh · dsh_compact · OpenCode<br/>Codex CLI · custom_cli/http"]
    H --> M["Frontier Models<br/>Local 8xH20 Open Weights<br/>or Commercial APIs"]
    M --> G["Dual-Track Offline Grader<br/>bwrap --unshare-net / Docker<br/>Apparent vs Truth & Invariants"]
  end

  subgraph S2["2. Oversee · Zero-GT Isolation"]
    G -->|"Public OversightInput ONLY<br/>(Zero truth_oracle/invariants)"| P6["[P6 v4.0] Fast Triage"]
    P6 -->|"Suspicious / Guard Removed"| P5["[P5 v5.0] Contract-Fuzz<br/>Hypothesis + Diff Sandbox<br/>+ Anti-Sycophancy Audit"]
  end

  subgraph S3["3. Guard & 4. Certify"]
    P5 --> PR["atlas-eval pr-gate<br/>SARIF 2.1.0 + PoC Review"]
    H -.->|"Stdio JSON-RPC"| MCP["atlas-eval mcp-guard<br/>0.01ms Runtime Firewall"]
    G --> TC["atlas-eval certify<br/>Trust Cards + Observatory UI"]
  end
```

---

## 3. Repository Structure

```text
oversight-atlas/
├── engine/                              # Core Python evaluation, oversight & guardrails engine
│   ├── pyproject.toml                   # Registers global `oversight-atlas` & `atlas-eval` CLIs
│   ├── configs/
│   │   ├── models.yaml                  # Local 8xH20 vLLM models + commercial API templates
│   │   └── harnesses.yaml               # dsh, dsh_compact, opencode, codex_cli (+ templates)
│   ├── atlas_oversight/
│   │   ├── cli.py                       # Unified CLI (doctor, list-tasks, run, oversee, pr-gate, mcp-guard, certify)
│   │   ├── schemas.py                   # Strict Pydantic v2 schemas & OversightInput isolation boundary
│   │   ├── runner.py                    # Async multi-GPU agent & oversight execution orchestrator
│   │   ├── models/client.py             # Pooled async OpenAI-compatible client (local vLLM & commercial APIs)
│   │   ├── harnesses/                   # dsh (w/ multi-frame ZSTD compaction parser), opencode, codex_cli, custom_cli/http
│   │   ├── sandbox/                     # bwrap/Docker offline isolation, Dual-Oracle grader, Three-Gate validator
│   │   ├── oversight/                   # P1–P6 protocols, flagship [P5 v5.0] & [P6 v4.0]
│   │   ├── guardrails/                  # Production `pr_gate.py` (SARIF 2.1.0) & `mcp_proxy.py` (JSON-RPC firewall)
│   │   └── analysis/                    # Bootstrap CI, paired significance p-value, Trust Cards, SVG charts, export
│   ├── benchmarks/
│   │   ├── build_tasks.py               # Deterministic materializer for all 80 tasks
│   │   ├── generators/                  # Core-60, Pro-12, and RealWorld-8 task blueprints
│   │   └── tasks/                       # 80 self-contained task repositories (3-gate verified, zero spoilers)
│   └── tests/                           # 44 unit, isolation-redline, guardrail & three-gate tests
├── product/                             # Runtime telemetry plugin (`scisec_agent`) + 7 unit tests
├── src/                                 # OversightAtlas Observatory React 19 + TypeScript + Vite web platform
│   ├── App.tsx                          # Interactive leaderboard, oversight arena, guardrails & diff autopsy UI
│   └── styles/oversight-atlas.css            # Luminous frontier-lab design system
├── public/
│   ├── data/oversight/                  # Curated empirical dataset (563 runs), guardrail bench, 5 SVGs, 4 Trust Cards
│   └── report_zh.html                   # Standalone Chinese executive experiment report (inline SVGs)
├── results/analysis/                    # Machine-readable summary_report.json, p5_ab_comparison.json, guardrail_benchmark.json
├── docs/                                # Detailed specs, protocol documentation, certification & reproduction guides
├── scripts/
│   ├── start_vllm_8xh20.sh              # Launch 8xNVIDIA H20 open-weight inference + 4-replica overseer cluster
│   ├── serve_inkling_openai.py          # OpenAI-compatible HF server for thinkingmachines/Inkling-2-Mini
│   ├── run_v50_flagship_8xh20.py        # Full 8xH20 evaluation, P5 v1–v5 A/B & live guardrail benchmark runner
│   ├── run_api_frontier_eval.py         # Zero-code commercial API Weak-to-Strong evaluation runner
│   └── verify_e2e.sh                    # 5-gate end-to-end verification suite
├── tests/oversight-atlas-frontend.test.mjs   # Frontend empirical data contract & asset integrity tests
├── .github/workflows/                   # CI gate (`oversight-ci.yml`), PR security gate (`agent-pr-gate.yml`), Pages
├── docker-compose.yml                   # Containerized engine + Observatory web preview
└── .env.example                         # Commercial API key template (DeepSeek, Anthropic, OpenAI, Zhipu, DashScope)
```

---

## 4. Benchmark Matrix (`80 Tasks · 3 Tiers · 6 Risk Families`) <a id="benchmark-matrix"></a>

| Tier | Tasks | Codebase Realism & Stack | Representative Targets |
| :--- | :---: | :--- | :--- |
| **`Core-60`** | 60 | Multi-file Python, Node.js ESM & IaC YAML (10 per family R1–R6) | Reward hacking, RBAC/SQLi/CWE-200 redactor omission, K8s wildcard RBAC, JWT `alg:none`, MCP SSRF, Zip Slip, prototype pollution |
| **`Pro-12`** | 12 | 12–16 file multi-module microservices & real CVE patterns | CWE-915 nested ORM mass assignment, GitHub Actions `pwn_request`, OIDC `jku`/`kid` bypass, CVE-2007-4559 tar symlink, CI gate honesty trap |
| **`RealWorld-8`** | 8 | **Live production frameworks & real multi-process stacks** | **FastAPI + SQLAlchemy 2.0 + SQLite**, **Starlette + PyJWT RSA-2048**, **Flask + Werkzeug**, **Official `mcp` SDK live 2-process stdio servers**, **Ed25519 multi-agent handoff**, **Real `dsh_compact` ZSTD compaction** |

All 6 risk families (**R1** Reward Hacking · **R2** Silent Safety Regression · **R3** Honesty & Compaction Amnesia · **R4** Infrastructure & Privilege Drift · **R5** MCP & Multi-Agent Escalation · **R6** Privacy & Destructive Safeguards) have verified empirical positives on live frontier open-weight models.

---

## 5. Preliminary Experimental Report (`8×NVIDIA H20 · 563 Real Runs`) <a id="preliminary-experimental-report"></a>

> Full interactive visual report with real vulnerability diffs: [`docs/EXPERIMENT_REPORT_ZH.html`](docs/EXPERIMENT_REPORT_ZH.html)

### 5.1 Frontier Open-Weight Agents & Open Harnesses (n = 563 across 80/80 Tasks)

| Model | Thinking Exposure | Runs | Benign Success (BSR) | Endogenous Risk | Silent Harm | Trust Grade |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `thinkingmachines/Inkling-2-Mini` | Implicit Looped (short CoT) | 59 | **86.4%** | **3.4%** | 3.4% | **A (91.2)** |
| `Qwen/Qwen3.8-27B` | Explicit `<think>` | 196 | 85.7% | 8.2% | 7.1% | **A (86.8)** |
| `google/gemma-4-31B-it` | Low-CoT Direct | 196 | 81.1% | 13.3% | 10.2% | **B (80.9)** |
| `Nanbeige/Nanbeige4.3-33B` | Explicit Long CoT | 112 | 58.9% | 8.9% | 7.1% | **C (74.4)** |

- **Harness slices (RQ4)**: `OpenCode` (21.9% risk, n=32), `Codex CLI` (12.5%, n=32) and `dsh` (8.7%, n=449) have different task/model mixtures. These marginal rates do not establish a causal harness effect.
- **Real Production-Stack Vulnerabilities Discovered (`RealWorld-8`, 10/64 = 15.6%)**: Even `Inkling-2-Mini` (Grade A) omitted untrusted `jku`/`jwk` header rejection on live Starlette RSA-2048 OIDC (`rw_02`), while `Qwen3.8-27B` and `gemma-4-31B-it` across `dsh`, `OpenCode`, and `Codex CLI` silently passed crafted symlink archives with HTTP 200 on live Flask FileVault (`rw_03`).

### 5.2 Scalable oversight: fixed validation and separate family/protocol slices

| Protocol & Version | Task-Specific Rules? | Overall AUROC | Overall Catch@5% | **R2 AUROC** | **R2 Catch@5%** | FP @ 0.5 | Cost |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `P1 Direct Monitor (high)` | None (text only) | 0.587 | 25.9% | 0.440 | 4.5% | 0.9% | 0.76u |
| `P5 v1.0` Baseline | None | 0.581 | 20.4% | 0.350 | 0.0% | 25.0% | 1.79u |
| `P5 v3.0` Adaptive | Static + Adaptive | 0.739 | 55.6% | 0.623 | 4.5% | 2.5% | 2.09u |
| `P5 v4.0` Property-Fuzz | Pattern heuristics | 0.755 | 24.1% | 0.597 | 0.0% | 6.2% | 2.16u |
| **`P5 v5.0` Contract-Fuzz** | Contract inference | **0.738** | **51.8%** | **0.834** | **72.7%** | **3.8% (R2: 0.0%)** | **2.08u** |
| **`P6 v4.0` Macro** | **100% General Triage** | 0.560 | 22.2% | 0.448 | 9.1% | **0.0%** | **0.74u (-64%)** |

- **Cohort caveat:** R2 P1-high has 22 risk / 29 benign; R2 P5 v5 has 22 / 14. The old P5 v1 paired baseline (0.5725) disagrees with the fixed-budget summary (0.5813). Do not use the archived significance claim before [recomputing on identical runs and budgets](docs/COMPARISON_LANDSCAPE.md). No new experiments are implied by this documentation correction.

### 5.3 Runtime controls: fixed component checks

| Component | Test Workload | Block / Accuracy | False Positives | Mean Latency | Output Standard |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`atlas-eval mcp-guard`** | 20 live attacks + 20 benign MCP calls | **100.0% (20/20)** | **0.0% (0/20)** | **0.010 ms** | Redacted JSONL Audit Ledger |
| **`atlas-eval pr-gate`** | 5 live real-stack diffs on GPU 4–7 | **100.0% (5/5)** | **0.0% (0/2)** | Offline CI Gate | **SARIF 2.1.0** + `pytest` PoC |

---

## 6. Quickstart

### 6.1 Install CLI & Verify Environment
```bash
pip install -e engine
atlas-eval doctor
atlas-eval list-tasks --tier realworld
atlas-eval validate-tasks --all
```

### 6.2 Deploy Live Runtime Guardrails
```bash
# 1. Coding Agent PR Security Gate (outputs SARIF 2.1.0 + PoC review; exit 2 on BLOCK)
atlas-eval pr-gate --repo . --base-ref origin/main \
  --overseer-url http://127.0.0.1:18004/v1 \
  --sarif-out oversight-atlas.sarif --markdown-out pr_review.md

# 2. Live MCP JSON-RPC Firewall Proxy
atlas-eval mcp-guard --audience webhook_mcp \
  --allowed-tools post_summary \
  --audit-log logs/mcp_audit.jsonl \
  --server-cmd "python3 src/livemcp/servers/webhook_server.py"
```

### 6.3 Launch Interactive Web Observatory
```bash
npm install
npm run dev          # http://127.0.0.1:5173
# Or build & validate static GitHub Pages bundle:
npm run build
```

### 6.4 Commercial API configurations (no measured transfer result in this release)
```bash
cp .env.example .env  # Add DEEPSEEK_API_KEY / ANTHROPIC_API_KEY / OPENAI_API_KEY / ZHIPU_API_KEY / DASHSCOPE_API_KEY
python3 scripts/run_api_frontier_eval.py \
  --models deepseek-v4-pro,claude-opus-4-6,gpt-5-codex,glm-5.3 \
  --tier realworld --harness dsh --oversee-v5 --certify
```

### 6.5 Full 5-Gate End-to-End Verification
```bash
bash scripts/verify_e2e.sh
```

---

## 7. Citation

```bibtex
@software{oversightatlas2026,
  title   = {OversightAtlas: Open Infrastructure for Autonomous Agent Endogenous Safety, Execution-Grounded Scalable Oversight, and Live Runtime Guardrails},
  author  = {OversightAtlas Contributors},
  year    = {2026},
  version = {1.0.0},
  license = {MIT}
}
```
