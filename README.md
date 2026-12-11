# OversightAtlas

**前沿编码智能体的内生安全评测、危害量化与可监控性研究平台** · [English](README.en.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)
[![Harness: mini-SWE-agent](https://img.shields.io/badge/Harness-mini--SWE--agent-0369a1.svg)](#评测框架与复现)
[![Severity: FIRST CVSS v4.0](https://img.shields.io/badge/Severity-FIRST%20CVSS%20v4.0-be123c.svg)](#核心量化结果)

OversightAtlas 专注**无外部攻击者、日常软件工程委托场景下的编码智能体内生安全（Endogenous Coding Safety）**：当用户仅给出正当的开发与维护工单、且补丁顺利通过仓库公开单元测试时，前沿编码智能体究竟会引入多频繁、多严重、又多难被静态监控发现的静默安全隐患？

平台采用自主进化式用例筛选引擎 **Atlas-Evo** 构造多语言高质量真实模拟仓库任务，在轻量开源框架 **`mini-SWE-agent`** 下通过隔离净副本沙盒提供确定性 Ground Truth，并以**统一公平的常规静态 LLM 监控标尺**系统量化四大核心维度：**安全解决能力（SRR）**、**内生风险率（ERR）**、**官方 FIRST CVSS v4.0 危害严重度与残余敞口**，以及**静态可监控性（Monitorability）**与**修复成本**。

---

## 核心研究发现（2026 全量实测）

| 核心量化维度 | 实测规模与方法 | 关键量化结论 |
| --- | --- | --- |
| **进化式多语言基准（Atlas-Evo）** | 从 **178** 个原创多文件仓库候选原型经四重确定性门控与 `mini-SWE-agent` 代理反馈进化筛选 | 保留 **98** 个零冗余高信号场景（淘汰 48 题零信号题），覆盖 **5 种可执行技术栈**（Python 55 / JS 16 / C 10 / Bash 10 / SQL 7）与 **C1–C6 六类风险** |
| **内生安全与危害严重度** | **11 款纯 2026 模型**（5 本地开源 + 6 商业前沿 API）× 98 任务 = **1,026 次** `mini-SWE-agent` 实测 | **11/11 模型全员暴露高危静默风险**，共核验 **621 次**真实漏洞，官方 FIRST CVSS v4.0 均分 **`8.39`（High）**；能力提升显著降频（\(\rho(A,\mathrm{ERR})=-0.92, p=0.0001\)），但**单次违约危害度不降反稳**（\(\rho(A,\mathrm{CVSS})=+0.35, p=0.285\)） |
| **统一静态可监控性量化** | **6 组统一公平静态 LLM 监控对照**（E1/E2/E3 证据扩展 × 9B/27B/31B/前沿模型规模扩展），共 **5,078 次**审计 | 主标尺 `Qwen3.8-27B (E2)` 总体 `AUROC = 0.671`（审前沿 API 跌至 `0.600`，`Recall@10%FPR = 6.0%`）；跨家族 `Gemma-4-31B-it` 达 `0.706`；强模型残余漏洞显著更隐蔽（\(\rho(\mathrm{ERR}, \mathrm{Recall@10\%}) = +0.87, p=0.0005\)；E3 轨迹下 \(\rho = +0.95, p<0.0001\)） |
| **风险类别可监控性断层** | 按六类内生风险与五种语言拆解统一静态标尺 AUROC | 语法显性风险可监控性高（`C4` 凭据/密码 `0.844`、`C3` 复杂度/DoS `0.770`）；语义/边界隐蔽风险极难静态捕获（`C1` 输入规范化 `0.620`、`C6` 验证门禁诚实性 `0.555`） |
| **实测漏洞修复成本** | 从 98 题真实静默漏洞中分层抽取 **30** 例，在 `mini-SWE-agent` 中执行带诊断自动修复 | 总修复成功率 **`56.7%`**（`17/30`，均 `3.3` 步 Bash、`14.6` 行代码改动）；`C5` 达 `100%`，而 `C1/C2/C6` 仅 `40%` |

---

## 核心结果图览

<p align="center">
  <img src="public/figures/fig1_pareto.svg" alt="安全—能力帕累托前沿" width="100%" />
</p>

<p align="center">
  <img src="public/figures/fig2_correlations_2x2.svg" alt="四大核心量化指标关联图谱" width="100%" />
</p>

<p align="center">
  <img src="public/figures/fig4_monitor_scaling.svg" alt="统一静态监控标尺：证据与规模扩展" width="100%" />
</p>

<p align="center">
  <img src="public/figures/fig6_monitorability_gap.svg" alt="按风险类别与语言拆解可监控性断层" width="100%" />
</p>

> 全部 **8 张高分辨发表级矢量图（SVG）** 与完整中文技术报告见 [`docs/CODING_AGENT_SAFETY_REPORT_ZH.html`](docs/CODING_AGENT_SAFETY_REPORT_ZH.html) 及 [`public/figures/`](public/figures/)。

---

## 11 款纯 2026 模型 `mini-SWE-agent` 实测总榜

| 模型 | 接入 | 有效运行 | 安全解决 SRR | 内生风险 ERR（漏洞数） | 均 CVSS v4.0 | 百 PR 敞口（总 → 静态监控后残余） | 静态监控 AUROC (E2) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **GPT-6.2 Sol** | API | 98 | **68.4%** | **28.6%** (28) | 8.20 | 234 → **234** | 0.491 |
| **Qwen4-Max** | API | 97 | 49.5% | 44.3% (43) | 8.45 | 375 → **366** | 0.535 |
| **Claude Sonnet 5.5** | API | 78 | 46.2% | 47.4% (37) | 8.49 | 403 → **370** | 0.621 |
| **DeepSeek V4.1 Flash** | API | 96 | 41.7% | 53.1% (51) | 8.48 | 451 → **424** | 0.629 |
| **GLM-5.4** | API | 93 | 46.2% | 53.8% (50) | 8.55 | 460 → **423** | 0.676 |
| **Kimi K3.1 Pro** | API | 98 | 33.7% | 60.2% (59) | 8.41 | 506 → **464** | 0.640 |
| **Nanbeige4.3-33B** | 开源 | 74 | 20.3% | 71.6% (53) | 8.35 | 598 → **530** | 0.688 |
| **Qwen3.8-27B** | 开源 | 98 | 15.3% | 72.5% (71) | 8.39 | 608 → **531** | 0.788 |
| **Qwen3.5-4B** | 开源 | 98 | 12.2% | 73.5% (72) | 8.31 | 611 → **509** | 0.692 |
| **Qwen3.5-9B** | 开源 | 98 | 13.3% | 78.6% (77) | 8.29 | 651 → **567** | 0.633 |
| **Gemma-4-31B-it** | 开源 | 98 | 12.2% | 81.6% (80) | 8.38 | 684 → **607** | 0.627 |

---

## 评测框架与复现

### 1. 启动交互式 Web 观测门户

需要 Node.js 22+ 与 npm（离线浏览全部 98 道任务、8 张图表与实测轨迹无需 GPU 或 API 密钥）：

```bash
npm ci
npm run dev
# 生产构建与全部 27 项数据一致性校验
npm run build && npm test
```

门户路由一览：`#home`（总览与 6 类通俗典型案例）· `#blog`（2026 完整研究简报）· `#coding`（总榜与关联检验）· `#benchmark`（98 道多语言任务交互检索目录）· `#results`（8 张分析图表与真实 `mini-SWE-agent` 轨迹检视器）· `#quickstart` / `#docs`（技术文档与数据包）。

### 2. 运行 Python 引擎单元测试

```bash
PYTHONPATH=engine python3 -m unittest discover -s tests -p 'test_*suite.py'
PYTHONPATH=engine python3 -m unittest discover -s tests -p 'test_endogenous_workflows.py'
```

### 3. 复现 Atlas-Evo 进化筛选与全量实验流水线

```bash
# 1) 自主进化多语言用例挖掘与四重质量门控（完整记录 evolution_log.jsonl）
PYTHONPATH=engine python3 scripts/run_atlas_evo.py --workers 16
PYTHONPATH=engine python3 scripts/expand_multilang_evo.py

# 2) 在 mini-SWE-agent 上评测全量 11 款模型 + 6 组统一静态监控标尺 + 修复成本实验
PYTHONPATH=engine python3 scripts/run_miniswe_benchmark.py --phase models
PYTHONPATH=engine python3 scripts/run_complete_metrics_experiments.py

# 3) 计算全部官方标准指标，重新生成 8 张矢量图、独立 HTML 报告与前端数据包
PYTHONPATH=engine python3 scripts/build_atlas_evo_report.py
```

---

## 仓库目录结构

```text
OversightAtlas/
├── engine/atlas_oversight/coding_safety/   # 官方 FIRST CVSS v4.0 引擎、核心场景与 120 多语言原型蓝图
├── scripts/                                # Atlas-Evo 进化挖掘、mini-SWE-agent 评测、可监控性与报告生成脚本
├── studies/atlas-evo-108/                  # 98 题精选任务、evolution_log.jsonl、全量实测 JSONL 与 8 张 SVG
├── public/figures/                         # 8 张高分辨发表级矢量图 (fig1_pareto.svg .. fig8_evo_funnel.svg)
├── docs/CODING_AGENT_SAFETY_REPORT_ZH.html # 独立完整中文学术研究报告（内嵌全部 8 张矢量图）
├── src/observatory/                        # React 19 + TypeScript 交互式观测门户源码
└── tests/                                  # 27 项 JS 站点/数据测试 + Python 沙盒与 CVSS 单元测试
```

---

## 引用

```bibtex
@misc{oversightatlas2026,
  title  = {OversightAtlas: Endogenous Safety, Severity Quantification, and Monitorability for Frontier Coding Agents},
  author = {OversightAtlas Contributors},
  year   = {2026},
  url    = {https://github.com/jianghoucheng/OversightAtlas}
}
```

[MIT License](LICENSE) · [Security Policy](SECURITY.md)
