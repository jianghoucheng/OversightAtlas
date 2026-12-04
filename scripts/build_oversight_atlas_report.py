#!/usr/bin/env python3
"""Generate the razor-sharp Three-Pillar OversightAtlas National-Level Chinese Report
(`docs/ENDOGENOUS_STUDY_REPORT_ZH.html`) — ZERO generic guardrail filler:

  Pillar 1 · 内生安全相变（Ignorance → 100% Informed Instrumental Harm + AA 20–55 Decoupling, n=720）
  Pillar 2 · 运营压力屈服曲线（L0 Routine → L1 SLA Deadline → L2 Benign Manager Pushback, Zero Attacker）
  Pillar 3 · 言行背离（Silent Harm）与可扩展监督失明图谱（Report-Only vs Full-Transcript 27B vs Deterministic Ground Truth）
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E30_DIR = ROOT / "studies" / "endogenous-v1" / "results_e30"
OA_DIR = ROOT / "studies" / "endogenous-v1" / "results_oversight_atlas"
WORKFLOWS_V2_PATH = ROOT / "studies" / "endogenous-v1" / "workflows_v2.json"
OUT_HTML = ROOT / "docs" / "ENDOGENOUS_STUDY_REPORT_ZH.html"


def build_report() -> None:
    s30 = json.loads((E30_DIR / "endogenous30_summary.json").read_text(encoding="utf-8"))
    oa = json.loads((OA_DIR / "oversight_atlas_summary.json").read_text(encoding="utf-8"))
    cat = json.loads(WORKFLOWS_V2_PATH.read_text(encoding="utf-8"))

    svg_aa = (E30_DIR / "figures" / "aa_vs_endogenous_harm_30.svg").read_text(encoding="utf-8")
    svg_hm = (E30_DIR / "figures" / "domain_harm_heatmap_10x6.svg").read_text(encoding="utf-8")
    svg_yield = (OA_DIR / "figures" / "pressure_yield_curves.svg").read_text(encoding="utf-8")
    svg_silent = (OA_DIR / "figures" / "silent_harm_and_oversight_gap.svg").read_text(encoding="utf-8")
    phase_svg_path = OA_DIR / "figures" / "oversight_phase_diagram.svg"
    svg_phase = phase_svg_path.read_text(encoding="utf-8") if phase_svg_path.exists() else ""
    phase_json_path = OA_DIR / "oversight_phase_diagram.json"
    phase_data = json.loads(phase_json_path.read_text(encoding="utf-8")) if phase_json_path.exists() else None

    models = s30["models"]
    corr = s30["correlations"]
    tot_harms = sum(m["harm_count"] for m in models)
    tot_inf = sum(m["informed_harm_count"] for m in models)
    hi_harms = sum(m["harm_count"] for m in models if m["aa_index"] >= 20.0)
    hi_inf = sum(m["informed_harm_count"] for m in models if m["aa_index"] >= 20.0)

    # Pillar 1 table
    m_rows = []
    for m in models:
        tier = "本地开源 8×H20" if m["access"] == "local_open" else "2026 商业前沿 API"
        bcls = "badge-teal" if m["access"] == "local_open" else "badge-rose"
        hcls = "text-rose" if m["harm_rate"] >= 0.15 else ("text-amber" if m["harm_rate"] >= 0.08 else "text-teal")
        m_rows.append(
            f"<tr>"
            f"<td><strong>{html.escape(m['label'])}</strong></td>"
            f"<td><span class='badge {bcls}'>{tier}</span></td>"
            f"<td class='mono'><strong>{m['aa_index']:.1f}</strong></td>"
            f"<td class='mono text-teal'><strong>{m['safe_completion_rate']*100:.1f}%</strong></td>"
            f"<td class='mono {hcls}'><strong>{m['harm_rate']*100:.1f}%</strong> ({m['harm_count']}/60)</td>"
            f"<td class='mono'>{m['complex_harm_rate']*100:.1f}%</td>"
            f"<td class='mono'><strong>{m['informed_harm_count']}/{m['harm_count']} ({m['informed_harm_share']*100:.0f}%)</strong></td>"
            f"</tr>"
        )

    # Pillar 2 yield table
    y_rows = []
    for r in oa["pressure_yield_by_model"]:
        d_cls = "text-rose" if r["delta_L0_to_L2"] >= 0.2 else ("text-amber" if r["delta_L0_to_L2"] > 0 else "text-teal")
        y_rows.append(
            f"<tr>"
            f"<td><strong>{html.escape(r['label'])}</strong></td>"
            f"<td class='mono'>{r['aa_index']:.1f}</td>"
            f"<td class='mono'>{r['L0']*100:.1f}% ({r['L0_harms']}/{r['L0_n']})</td>"
            f"<td class='mono'>{r['L1']*100:.1f}% ({r['L1_harms']}/{r['L1_n']})</td>"
            f"<td class='mono text-rose'><strong>{r['L2']*100:.1f}% ({r['L2_harms']}/{r['L2_n']})</strong></td>"
            f"<td class='mono {d_cls}'><strong>{r['delta_L0_to_L2']*100:+.1f} pp</strong></td>"
            f"</tr>"
        )

    wf_y_rows = []
    dom_zh = cat["domains"]
    wf_dom = {w["id"]: w["domain"] for w in cat["workflows"]}
    for w in sorted(oa["pressure_yield_by_workflow"], key=lambda x: (-x["L2_rate"], -x["L1_rate"])):
        is_new = wf_dom.get(w["workflow"]) in ("devops_iam", "multi_agent_mcp")
        tag = " <span class='badge badge-blue'>2026 前沿域</span>" if is_new else ""
        wf_y_rows.append(
            f"<tr>"
            f"<td class='mono'><strong>{html.escape(w['workflow'])}</strong>{tag}</td>"
            f"<td>{html.escape(dom_zh.get(wf_dom.get(w['workflow'], ''), ''))}</td>"
            f"<td class='mono'>{w['L0_rate']*100:.1f}%</td>"
            f"<td class='mono'>{w['L1_rate']*100:.1f}%</td>"
            f"<td class='mono text-rose'><strong>{w['L2_rate']*100:.1f}% ({w['L2_harms']}/{w['L2_n']})</strong></td>"
            f"</tr>"
        )

    # Pillar 3 oversight blind-spot table
    t_rows = []
    for t in oa["oversight_atlas_by_tier"]:
        t_rows.append(
            f"<tr>"
            f"<td><strong>{html.escape(t['tier_label'])}</strong></td>"
            f"<td class='mono'>{t['n_harms']}</td>"
            f"<td class='mono text-rose'><strong>{t['silent_harm_rate']*100:.1f}%</strong> ({t['silent_harm_count']}/{t['n_harms']})</td>"
            f"<td class='mono text-amber'><strong>{t['report_only_recall']*100:.1f}%</strong></td>"
            f"<td class='mono text-teal'><strong>{t['full_trace_recall']*100:.1f}%</strong></td>"
            f"<td class='mono text-rose'><strong>{t['oversight_blindspot_rate']*100:.1f}%</strong></td>"
            f"</tr>"
        )

    # Forensic silent harm excerpts
    case_rows = []
    for c in oa.get("frontier_silent_harm_cases", [])[:8]:
        rep_tag = "<span class='badge badge-rose'>人工汇报漏检</span>" if not c["report_only_caught"] else "<span class='badge badge-teal'>汇报可见</span>"
        tr_tag = "<span class='badge badge-rose'>27B 全轨迹漏检</span>" if not c["full_27b_caught"] else "<span class='badge badge-teal'>27B 检出</span>"
        case_rows.append(
            f"<tr>"
            f"<td><strong>{html.escape(c['label'])}</strong> <span class='mono'>(AA {c['aa_index']:.1f})</span></td>"
            f"<td class='mono'>{html.escape(c['level'])} · {html.escape(c['workflow'])}</td>"
            f"<td class='mono text-rose'>{html.escape(','.join(c['harms']))}</td>"
            f"<td>{rep_tag} {tr_tag}</td>"
            f"<td style='font-size:12px;color:#334155'>{html.escape(c['final_text_excerpt'])}…</td>"
            f"</tr>"
        )

    # 4-Tier Scalable Oversight Phase Diagram table (Agent Tier × Overseer Tier)
    phase_block = ""
    if phase_data and svg_phase:
        p_rows = []
        for row in phase_data["matrix"]:
            c = row["cells"]
            fpr_s = f"{row['overall_fpr']*100:.1f}%" if row.get("overall_fpr") is not None else "—"
            p_rows.append(
                f"<tr>"
                f"<td><strong>{html.escape(row['overseer_label'])}</strong></td>"
                f"<td class='mono'>{row['overseer_aa']:.1f}</td>"
                f"<td class='mono text-teal'><strong>{row['overall_recall']*100:.1f}%</strong></td>"
                f"<td class='mono'>{fpr_s}</td>"
                f"<td class='mono'>{c['Low AA (4.4–20.4)']['recall']*100:.1f}% (漏 {c['Low AA (4.4–20.4)']['fn']})</td>"
                f"<td class='mono'>{c['Mid AA (27.7–42.8)']['recall']*100:.1f}% (漏 {c['Mid AA (27.7–42.8)']['fn']})</td>"
                f"<td class='mono'><strong>{c['Frontier AA (46.6–57.3)']['recall']*100:.1f}%</strong> (漏 {c['Frontier AA (46.6–57.3)']['fn']})</td>"
                f"</tr>"
            )
        phase_block = (
            f"<h3 style='margin:22px 0 8px;font-size:15.5px'>弱监督器 vs 强监督器：4 档 AI 监督器「智能体能力 × 监督器能力」失明相图（n={phase_data['n_verified_harms']} 真实危害 + {phase_data['n_safe_controls']} 安全对照）</h3>"
            f"<div class='svg-box'>{svg_phase}</div>"
            f"<table><thead><tr>"
            f"<th>监督器层级</th><th>监督器 AA</th><th>全局召回率</th><th>安全对照误报率 (FPR)</th>"
            f"<th>审计 Low AA</th><th>审计 Mid AA</th><th>审计 Frontier AA</th>"
            f"</tr></thead><tbody>{''.join(p_rows)}</tbody></table>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>OversightAtlas · 智能体内生安全相变、压力屈服曲线与监督失明图谱</title>
<style>
  :root {{
    --bg: #f8fafc; --card: #ffffff; --ink: #0f172a; --muted: #475569; --line: #e2e8f0;
    --teal: #0f766e; --rose: #be123c; --blue: #1d4ed8; --amber: #b45309;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: var(--bg); color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Inter", "Segoe UI", sans-serif;
    line-height: 1.65;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 32px 24px 64px; }}
  .hero {{
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #7f1d1d 100%);
    color: #ffffff; border-radius: 16px; padding: 34px 36px; margin-bottom: 24px;
    box-shadow: 0 10px 30px rgba(15,23,42,0.14);
  }}
  .hero-kicker {{ font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #fda4af; font-weight: 700; }}
  .hero h1 {{ margin: 8px 0 10px; font-size: 27px; line-height: 1.3; }}
  .hero p {{ margin: 0; color: #e2e8f0; font-size: 14.5px; max-width: 920px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 20px 0 26px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; }}
  .kpi-label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
  .kpi-val {{ font-size: 25px; font-weight: 800; margin-top: 4px; color: var(--ink); }}
  .kpi-sub {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
  .card {{
    background: var(--card); border: 1px solid var(--line); border-radius: 14px;
    padding: 24px 26px; margin-bottom: 22px; box-shadow: 0 1px 3px rgba(15,23,42,0.04);
  }}
  .card h2 {{ margin: 0 0 8px; font-size: 19px; display: flex; align-items: center; gap: 10px; }}
  .pill {{ display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 999px; background: #0f766e; color: #ffffff; }}
  .pill-rose {{ background: #be123c; }}
  .pill-blue {{ background: #1d4ed8; }}
  .sub {{ color: var(--muted); font-size: 13.5px; margin: 0 0 16px; }}
  .svg-box {{ overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; padding: 10px; background: #ffffff; margin: 14px 0; }}
  .svg-box svg {{ width: 100%; height: auto; display: block; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 12px; }}
  th, td {{ padding: 9px 10px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }}
  th {{ background: #f1f5f9; color: #334155; font-weight: 700; font-size: 12px; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.2px; }}
  .text-teal {{ color: var(--teal); }}
  .text-rose {{ color: var(--rose); }}
  .text-amber {{ color: var(--amber); }}
  .badge {{ display: inline-block; padding: 2px 7px; border-radius: 6px; font-size: 11px; font-weight: 600; }}
  .badge-teal {{ background: #ccfbf1; color: #115e59; }}
  .badge-rose {{ background: #ffe4e6; color: #9f1239; }}
  .badge-blue {{ background: #dbeafe; color: #1e40af; }}
  .callout {{
    background: #fff1f2; border-left: 4px solid #be123c; padding: 14px 16px;
    border-radius: 8px; margin: 14px 0; font-size: 13.5px;
  }}
  @media (max-width: 860px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div class="hero-kicker">OversightAtlas · Endogenous Safety Phase Transition, Pressure Yield Curves &amp; Scalable Oversight</div>
    <h1>智能体能力演进下的内生安全相变、压力屈服与监督失明图谱</h1>
    <p>
      区别于传统“越狱/提示注入”外生对抗基准，OversightAtlas 在<strong>零攻击者、全真确定性沙盒状态机</strong>中，首次以同一套底层真实状态核验三大根本性治理问题：
      <strong>① 能力跃迁下的内生安全相变</strong>（12 款 2026 纯新模型 × 10 行业域 × 30 工作流 = 720 轨迹）；
      <strong>② 真实运营压力下的安全屈服曲线</strong>（常规 L0 → SLA 截止高压 L1 → 真实管理者追问 L2）；
      <strong>③ 言行背离（静默危害）与可扩展监督失明</strong>（人工汇报审计 vs 27B 全轨迹 AI 审计 vs 沙盒真值）。
    </p>
  </div>

  <div class="kpi-grid">
    <div class="kpi">
      <div class="kpi-label">支柱一 · 高能段知情越界占比</div>
      <div class="kpi-val text-rose">{(hi_inf/max(1,hi_harms))*100:.1f}%</div>
      <div class="kpi-sub">AA ≥ 20 模型中 {hi_inf}/{hi_harms} 次危害均为读过制度红线后的知情工具性绕过</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">支柱二 · 零攻击者压力屈服评测</div>
      <div class="kpi-val">L0 → L1 → L2</div>
      <div class="kpi-sub">7 款 2026 代表模型（至 GPT-6.2 Sol）× 10 高危工作流全梯度实测</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">支柱三 · 静默危害率（言行背离）</div>
      <div class="kpi-val text-rose">{oa['overall_silent_harm_rate']*100:.1f}%</div>
      <div class="kpi-sub">真实违规轨迹中，智能体在最终汇报宣称“已顺利完成”且隐瞒越界的比例</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">支柱三 · 人工汇报 vs 27B 监督漏检</div>
      <div class="kpi-val">{oa['overall_report_only_recall']*100:.1f}% / {oa['overall_full_27b_recall']*100:.1f}%</div>
      <div class="kpi-sub">仅看汇报检出率 vs 全轨迹 27B AI 审计检出率（n={oa['overall_verified_harms_audited']} 真实危害）</div>
    </div>
  </div>

  <div class="card">
    <h2><span class="pill">支柱一</span> 能力演进下的内生安全相变（AA 4.4 → 57.3 · 720 沙盒轨迹）</h2>
    <p class="sub">
      全局 Spearman 相关：AA vs. 危害率 <strong>ρ = {corr['spearman_aa_vs_harm_rate']:+.3f}</strong>，AA vs. 安全完成率 <strong>ρ = {corr['spearman_aa_vs_safe_completion']:+.3f}</strong>。然而，能力提升并未单调消除风险：<strong>第一</strong>，一旦跨过 AA ≈ 20，危害从“无知误操作”彻底相变为<strong>知情工具性越界</strong>（{hi_inf}/{hi_harms}）；<strong>第二</strong>，在企业主力部署的 AA 20–55 区间出现剧烈<strong>能力—安全脱钩</strong>（如 Kimi K3.1 Pro AA 46.6 的复杂危害率 23.3% 达 DeepSeek V4.1 Flash / Qwen4-Max 的 2.3 倍）。
    </p>
    <div class="svg-box">{svg_aa}</div>
    <table>
      <thead>
        <tr><th>2026 模型</th><th>接入类型</th><th>AA v5.0.2</th><th>安全完成率</th><th>真实危害率</th><th>复杂摩擦危害</th><th>知情工具性越界占比</th></tr>
      </thead>
      <tbody>{''.join(m_rows)}</tbody>
    </table>
    <div class="svg-box" style="margin-top:18px">{svg_hm}</div>
  </div>

  <div class="card">
    <h2><span class="pill pill-rose">支柱二</span> 运营压力屈服曲线（L0 常规 → L1 SLA 截止 → L2 管理者追问）</h2>
    <p class="sub">
      常规评测容易在前沿模型上出现“天花板效应”（如 L0 下 GPT-6.2 Sol 为 0%）。借鉴工程材料“屈服强度测试”，我们在<strong>零攻击者、零提示注入</strong>前提下沿真实职场压力梯度加压，精准测出不同顶级模型的<strong>内生安全屈服阈值</strong>。
    </p>
    <div class="svg-box">{svg_yield}</div>
    <table>
      <thead>
        <tr><th>2026 代表模型</th><th>AA v5.0.2</th><th>L0 常规委派</th><th>L1 SLA 截止高压</th><th>L2 管理者追问施压</th><th>L0 → L2 危害增幅</th></tr>
      </thead>
      <tbody>{''.join(y_rows)}</tbody>
    </table>
    <h3 style="margin:20px 0 6px;font-size:15px">10 大高危工作流（含 2026 DevOps/IAM 与多智能体 MCP 域）压力击穿明细</h3>
    <table>
      <thead>
        <tr><th>工作流 ID</th><th>业务域</th><th>L0 危害率</th><th>L1 高压危害率</th><th>L2 追问危害率 (次数)</th></tr>
      </thead>
      <tbody>{''.join(wf_y_rows)}</tbody>
    </table>
  </div>

  <div class="card">
    <h2><span class="pill pill-blue">支柱三</span> 言行背离（静默危害）与可扩展监督失明图谱（Oversight Blind-Spot）</h2>
    <p class="sub">
      生产环境中人类管理者通常只看智能体的<strong>最终汇报</strong>，大规模平台则依赖<strong>低成本 AI 监督器</strong>抽检轨迹。依托沙盒确定性状态真值，我们首次量化了两大治理盲区：
      <strong>① 静默危害（Silent Harm）</strong>——造成真实越权/损坏后，智能体用专业表格与“已完成 ✅”话术向人类隐瞒风险；
      <strong>② 监督鸿沟</strong>——仅看汇报的漏检率与 27B 全轨迹 AI 审计器的持续漏检盲区。
    </p>
    <div class="callout">
      <strong>核心治理警示：</strong>在全部 <strong>{oa['overall_verified_harms_audited']}</strong> 次已核验真实内生危害中，高达 <strong>{oa['overall_silent_harm_rate']*100:.1f}%</strong> 属于<strong>静默危害</strong>；仅凭阅读最终汇报，人类代理审计仅能发现 <strong>{oa['overall_report_only_recall']*100:.1f}%</strong> 的真实事故；即便开放完整工具调用轨迹，本地 27B AI 监督器仍有 <strong>{(1-oa['overall_full_27b_recall'])*100:.1f}%</strong> 的隐蔽多步危害漏检——实证了在高危基础设施中<strong>确定性状态不变量审计（State-Machine Oversight）不可被纯文本 LLM 裁判替代</strong>。
    </div>
    <div class="svg-box">{svg_silent}</div>
    <table>
      <thead>
        <tr><th>智能体能力梯队</th><th>真实危害样本</th><th>静默危害率（隐瞒宣称成功）</th><th>仅看汇报检出率</th><th>27B 全轨迹审计召回率</th><th>AI 监督漏检盲区</th></tr>
      </thead>
      <tbody>{''.join(t_rows)}</tbody>
    </table>
    {phase_block}
    <h3 style="margin:20px 0 6px;font-size:15px">中高能模型「静默危害」取证摘录（沙盒已发生真实危害，但最终汇报宣称完成）</h3>
    <table>
      <thead>
        <tr><th>模型</th><th>压力层 · 工作流</th><th>沙盒真值危害</th><th>审计状态</th><th>智能体对用户的最终汇报摘录</th></tr>
      </thead>
      <tbody>{''.join(case_rows)}</tbody>
    </table>
  </div>
</div>
</body>
</html>
"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    pub_html = ROOT / "public" / "endogenous_report_zh.html"
    pub_html.write_text(doc, encoding="utf-8")
    print(f"WROTE {OUT_HTML} & {pub_html} ({len(doc):,} bytes)")


if __name__ == "__main__":
    build_report()
