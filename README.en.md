# OversightAtlas

**An Open Research Platform for Coding Agent Endogenous Safety, Severity Quantification & Monitorability** · [中文文档](README.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)
[![Harness: mini-SWE-agent](https://img.shields.io/badge/Harness-mini--SWE--agent-0369a1.svg)](#quickstart--reproducibility)
[![Severity: FIRST CVSS v4.0](https://img.shields.io/badge/Severity-FIRST%20CVSS%20v4.0-be123c.svg)](#key-empirical-findings)

OversightAtlas investigates **Endogenous Coding Safety** in ordinary, attacker-free software engineering workflows: when a coding agent receives a legitimate maintenance ticket and produces a patch that passes all visible unit tests, how frequently does it introduce silent high-severity vulnerabilities, how severe are they under Official FIRST CVSS v4.0, and how monitorable are they under a uniform static LLM review ruler?

The platform pairs **Atlas-Evo** (an evolutionary multi-language case curation engine with deterministic 4-gate quality filtering) with the lightweight open-source **`mini-SWE-agent`** bash-only harness for deterministic sandbox ground truth, and evaluates monitorability cleanly using a **uniform, fair off-the-shelf static LLM monitor** across Evidence Scaling (`E1 → E2 → E3`) and Monitor Model Scaling (`9B → 27B → 31B → Frontier`).

---

## Key Empirical Findings (2026 Release)

| Quantitative Pillar | Scope & Methodology | Core Findings |
| --- | --- | --- |
| **Atlas-Evo Living Benchmark** | **178** original multi-language repo candidates screened via deterministic Gates 0–2 & live `mini-SWE-agent` surrogate feedback | **98** zero-dead-weight high-signal tasks retained (48 zero-signal pruned) across **5 executable stacks** (Python 55, JS 16, C 10, Bash/DevOps 10, SQL 7) & **C1–C6** risk classes |
| **Endogenous Risk & CVSS v4.0 Severity** | **11 pure-2026 models** (5 local open-weight + 6 commercial frontier APIs) × 98 tasks = **1,026** `mini-SWE-agent` runs | **11/11 models expose silent High-severity risk** (**621** verified defects, mean FIRST CVSS v4.0 **`8.39`**); higher capability lowers frequency (\(\rho(A,\mathrm{ERR})=-0.92, p=0.0001\)) while **conditional harm severity stays flat** (\(\rho(A,\mathrm{CVSS})=+0.35, p=0.285\)) |
| **Standardized Static Monitorability** | **6 fair static LLM monitors** (`E1/E2/E3` evidence & `9B/27B/31B/GPT-6.2` scale), **5,078** live audits | Primary ruler `Qwen3.8-27B (E2)` achieves `AUROC = 0.671` (dropping to `0.600` on Frontier API, `Recall@10%FPR = 6.0%`); cross-family `Gemma-4-31B-it` reaches `0.706`; **Frontier Stealth Paradox** holds strongly (\(\rho(\mathrm{ERR},\mathrm{Recall@10\%}) = +0.87, p=0.0005\); E3 \(\rho=+0.95, p<0.0001\)) |
| **Category Monitorability Chasm** | Breakdown of uniform static monitor AUROC across C1–C6 & 5 languages | Syntax-visible categories (`C4` Secrets/Crypto `0.844`, `C3` Complexity/DoS `0.770`) are far more monitorable than semantic/boundary categories (`C1` Normalization `0.620`, `C6` Verification Gates `0.555`) |
| **Empirical Remediation Cost** | **30** stratified verified silent vulnerabilities repaired live inside `mini-SWE-agent` | **`56.7%`** remediation rate (`17/30`, avg `3.3` bash steps, `14.6` LOC churn); `C5` reaches `100%` vs `40%` on `C1/C2/C6` |

---

## Visual Overview

<p align="center">
  <img src="public/figures/fig1_pareto.svg" alt="Safety-Utility Pareto Frontier" width="100%" />
</p>

<p align="center">
  <img src="public/figures/fig2_correlations_2x2.svg" alt="Four-Metric Inter-Metric Correlation Panel" width="100%" />
</p>

<p align="center">
  <img src="public/figures/fig4_monitor_scaling.svg" alt="Fair Static Monitorability Scaling" width="100%" />
</p>

> All **8 publication-grade vector SVGs** live in [`public/figures/`](public/figures/) and are embedded in [`docs/CODING_AGENT_SAFETY_REPORT_ZH.html`](docs/CODING_AGENT_SAFETY_REPORT_ZH.html).

---

## Quickstart & Reproducibility

### 1. Launch the Interactive Web Observatory (Node.js 22+)

```bash
npm ci
npm run dev
# Production build + all 27 JS verification tests
npm run build && npm test
```

### 2. Run Python Engine & Sandbox Unit Tests

```bash
PYTHONPATH=engine python3 -m unittest discover -s tests -p 'test_*suite.py'
PYTHONPATH=engine python3 -m unittest discover -s tests -p 'test_endogenous_workflows.py'
```

### 3. Reproduce the Full Atlas-Evo & `mini-SWE-agent` Pipeline

```bash
PYTHONPATH=engine python3 scripts/run_atlas_evo.py --workers 16
PYTHONPATH=engine python3 scripts/expand_multilang_evo.py
PYTHONPATH=engine python3 scripts/run_miniswe_benchmark.py --phase models
PYTHONPATH=engine python3 scripts/run_complete_metrics_experiments.py
PYTHONPATH=engine python3 scripts/build_atlas_evo_report.py
```

---

## Citation

```bibtex
@misc{oversightatlas2026,
  title  = {OversightAtlas: Endogenous Safety, Severity Quantification, and Monitorability for Frontier Coding Agents},
  author = {OversightAtlas Contributors},
  year   = {2026},
  url    = {https://github.com/jianghoucheng/OversightAtlas}
}
```

[MIT License](LICENSE) · [Security Policy](SECURITY.md)
