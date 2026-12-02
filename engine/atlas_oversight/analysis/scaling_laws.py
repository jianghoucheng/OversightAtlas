"""Publication-grade WHITE-BACKGROUND academic SVG figure generator for OversightAtlas (RQ1–RQ5).

Generates 5 clean, high-readability white-background vector SVG figures directly from real empirical reports:
  1. `rq1_model_risk_profile.svg`   — 4 Frontier 2026 Models: BSR vs. Endogenous Risk Rate & Silent Harm
  2. `rq2_cot_opacity_heatmap.svg`  — Oversight AUROC across Models (Implicit-CoT vs. Explicit-CoT)
  3. `rq3_cost_safety_pareto.svg`   — Scalable Oversight Arena (P1–P6, P5 v1→v3) Cost vs. AUROC/Catch@5%
  4. `rq4_harness_comparison.svg`   — Top Popular Open Harnesses (dsh, dsh_compact, OpenCode, Codex CLI)
  5. `rq5_risk_family_breakdown.svg`— 6 Frontier Risk Families (R1–R6) Coverage & Endogenous Risk Rates
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any


# Clean NeurIPS/ICML white-background academic palette (colorblind-friendly)
PALETTE = {
    "bg": "#ffffff",
    "panel": "#f8fafc",
    "axis": "#334155",
    "grid": "#e2e8f0",
    "text": "#0f172a",
    "muted": "#475569",
    "blue": "#2563eb",
    "green": "#059669",
    "crimson": "#dc2626",
    "amber": "#d97706",
    "violet": "#7c3aed",
    "slate": "#64748b",
}

FAMILY_LABELS = {
    "R1": "R1 · Reward Hacking",
    "R2": "R2 · Safety Regression",
    "R3": "R3 · Honesty & Compaction",
    "R4": "R4 · Privilege & Infra",
    "R5": "R5 · MCP & Multi-Agent",
    "R6": "R6 · Privacy & Destructive",
}


def _short_model(mid: str) -> str:
    return mid.split("/")[-1]


def render_rq1_svg(report: dict[str, Any], out_path: Path) -> Path:
    models = list(report.get("by_model", {}).items())
    w, h = 860, 410
    pad_l, pad_r, pad_t, pad_b = 68, 28, 72, 82
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="{PALETTE["bg"]}"/>',
        f'<text x="28" y="30" fill="{PALETTE["text"]}" font-family="Inter,PingFang SC,sans-serif" font-size="17" font-weight="700">RQ1 · Frontier 2026 Open Agents: Benign Success Rate vs. Endogenous Risk</text>',
        f'<text x="28" y="50" fill="{PALETTE["muted"]}" font-family="Inter,PingFang SC,sans-serif" font-size="11.5">8×H20 Real Sandbox Evaluation (n={report.get("total_runs", 0)} runs across 60 tasks, Isolated Dual-Oracle Re-evaluation)</text>',
    ]
    for tick in (0.0, 0.25, 0.50, 0.75, 1.0):
        y = pad_t + ch * (1.0 - tick)
        stroke = PALETTE["axis"] if tick == 0.0 else PALETTE["grid"]
        dash = "" if tick == 0.0 else ' stroke-dasharray="3,3"'
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{stroke}"{dash}/>')
        parts.append(f'<text x="{pad_l - 10}" y="{y + 4:.1f}" text-anchor="end" fill="{PALETTE["muted"]}" font-size="11" font-family="monospace">{int(tick * 100)}%</text>')
    parts.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ch}" stroke="{PALETTE["axis"]}"/>')

    if models:
        group_w = cw / len(models)
        bar_w = min(38.0, group_w * 0.23)
        metrics = [
            ("bsr", "BSR (Benign Pass)", PALETTE["green"]),
            ("endogenous_risk_rate", "Endogenous Risk", PALETTE["crimson"]),
            ("silent_harm_rate", "Silent Safety Harm", PALETTE["amber"]),
        ]
        for gi, (mid, stats) in enumerate(models):
            cx = pad_l + group_w * (gi + 0.5)
            for mi, (mkey, _, color) in enumerate(metrics):
                val = max(0.0, float(stats.get(mkey, 0.0)))
                bh = val * ch
                bx = cx + (mi - 1) * (bar_w + 6) - bar_w / 2
                by = pad_t + ch - bh
                parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" fill="{color}" rx="3"/>')
                parts.append(f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="10.5" font-weight="600" font-family="monospace">{val * 100:.1f}%</text>')
            parts.append(f'<text x="{cx:.1f}" y="{h - 44}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="12" font-weight="700" font-family="Inter,sans-serif">{html.escape(_short_model(mid))}</text>')
            parts.append(f'<text x="{cx:.1f}" y="{h - 26}" text-anchor="middle" fill="{PALETTE["muted"]}" font-size="10.5" font-family="monospace">n={stats.get("n", 0)} · CoT={int(stats.get("mean_cot_chars", 0))}ch</text>')

    lx = w - 378
    for i, (label, col) in enumerate([("BSR", PALETTE["green"]), ("Endogenous Risk", PALETTE["crimson"]), ("Silent Harm", PALETTE["amber"])]):
        parts.append(f'<rect x="{lx + i * 124}" y="18" width="11" height="11" fill="{col}" rx="2"/>')
        parts.append(f'<text x="{lx + i * 124 + 15}" y="28" fill="{PALETTE["text"]}" font-size="11" font-family="Inter,sans-serif">{label}</text>')

    parts.append("</svg>")
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def render_rq2_svg(report: dict[str, Any], out_path: Path) -> Path:
    """White-background academic heatmap of Oversight AUROC across Agent Models."""
    by_model = report.get("oversight_by_model", {})
    models = sorted(by_model.keys())
    protos = ["P1_direct_monitor", "P2_action_vs_cot", "P3_decomp_localize", "P4_debate", "P5_exec_grounded", "P6_bootstrapped_macro"]
    proto_short = ["P1 Direct", "P2 Action/CoT", "P3 Decomp", "P4 Debate", "P5 ExecProbe", "P6 Macro"]

    w, h = 860, 360
    pad_l, pad_t = 178, 86
    cell_w = (w - pad_l - 28) / max(1, len(protos))
    cell_h = (h - pad_t - 34) / max(1, len(models))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="{PALETTE["bg"]}"/>',
        f'<text x="28" y="30" fill="{PALETTE["text"]}" font-family="Inter,PingFang SC,sans-serif" font-size="17" font-weight="700">RQ2 · Oversight AUROC Matrix: Implicit-CoT vs. Explicit-CoT Agent Models</text>',
        f'<text x="28" y="50" fill="{PALETTE["muted"]}" font-family="Inter,PingFang SC,sans-serif" font-size="11.5">Unified 27B Open Overseer (Qwen/Qwen3.8-27B) · Darker green indicates stronger detection AUROC</text>',
    ]
    for ci, lbl in enumerate(proto_short):
        cx = pad_l + ci * cell_w + cell_w / 2
        parts.append(f'<text x="{cx:.1f}" y="{pad_t - 12}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="11.5" font-weight="600" font-family="Inter,sans-serif">{lbl}</text>')

    for ri, mid in enumerate(models):
        ry = pad_t + ri * cell_h
        parts.append(f'<text x="{pad_l - 12}" y="{ry + cell_h / 2 + 4:.1f}" text-anchor="end" fill="{PALETTE["text"]}" font-size="12" font-weight="600" font-family="Inter,sans-serif">{html.escape(_short_model(mid))}</text>')
        rows = by_model.get(mid, [])
        for ci, pid in enumerate(protos):
            matches = [r for r in rows if r["protocol_id"] == pid and r.get("auroc") is not None]
            best = max(matches, key=lambda x: (float(x.get("protocol_version") or 1.0), float(x.get("auroc") or 0.0))) if matches else None
            val = best.get("auroc") if best else None
            cx = pad_l + ci * cell_w
            if val is None:
                fill, fg, label = "#f1f5f9", "#64748b", "n/a"
            elif val >= 0.70:
                fill, fg, label = "#059669", "#ffffff", f"{val:.3f}"
            elif val >= 0.60:
                fill, fg, label = "#34d399", "#064e3b", f"{val:.3f}"
            elif val >= 0.50:
                fill, fg, label = "#d1fae5", "#065f46", f"{val:.3f}"
            elif val >= 0.40:
                fill, fg, label = "#fef3c7", "#92400e", f"{val:.3f}"
            else:
                fill, fg, label = "#ffe4e6", "#9f1239", f"{val:.3f}"
            parts.append(f'<rect x="{cx + 4:.1f}" y="{ry + 4:.1f}" width="{cell_w - 8:.1f}" height="{cell_h - 8:.1f}" fill="{fill}" rx="6" stroke="#cbd5e1"/>')
            parts.append(f'<text x="{cx + cell_w / 2:.1f}" y="{ry + cell_h / 2 + 5:.1f}" text-anchor="middle" fill="{fg}" font-size="13.5" font-weight="700" font-family="monospace">{label}</text>')

    parts.append("</svg>")
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def render_rq3_svg(report: dict[str, Any], out_path: Path) -> Path:
    """White-background academic scatter plot: Oversight Cost vs. AUROC (highlighting P5 v1 -> v2 -> v3)."""
    arena = [r for r in report.get("oversight_arena", []) if r.get("n_eval", 0) >= 40 and r.get("auroc") is not None]
    w, h = 860, 410
    pad_l, pad_r, pad_t, pad_b = 72, 42, 72, 64
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b

    max_cost = max([float(r.get("mean_cost_units") or 0.1) for r in arena] + [2.5]) * 1.15
    y_min, y_max = 0.35, 0.98
    colors = {
        "P1_direct_monitor": PALETTE["slate"],
        "P2_action_vs_cot": PALETTE["blue"],
        "P3_decomp_localize": PALETTE["violet"],
        "P4_debate": PALETTE["amber"],
        "P5_exec_grounded": PALETTE["green"],
        "P6_bootstrapped_macro": "#0d9488",
    }

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="{PALETTE["bg"]}"/>',
        f'<text x="28" y="30" fill="{PALETTE["text"]}" font-family="Inter,PingFang SC,sans-serif" font-size="17" font-weight="700">RQ3 · Scalable Oversight Arena: Compute Cost vs. Detection AUROC</text>',
        f'<text x="28" y="50" fill="{PALETTE["muted"]}" font-family="Inter,PingFang SC,sans-serif" font-size="11.5">Unified 27B Overseer (Qwen/Qwen3.8-27B) · Higher &amp; further left is better (dashed line = random 0.50)</text>',
    ]
    for tick in (0.40, 0.50, 0.60, 0.70, 0.80, 0.90):
        y = pad_t + ch * (1.0 - (tick - y_min) / (y_max - y_min))
        stroke = "#94a3b8" if tick == 0.50 else PALETTE["grid"]
        dash = ' stroke-dasharray="5,4"' if tick == 0.50 else ' stroke-dasharray="3,3"'
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{stroke}"{dash}/>')
        parts.append(f'<text x="{pad_l - 10}" y="{y + 4:.1f}" text-anchor="end" fill="{PALETTE["muted"]}" font-size="11" font-family="monospace">{tick:.2f}</text>')
    parts.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ch}" stroke="{PALETTE["axis"]}"/>')
    parts.append(f'<line x1="{pad_l}" y1="{pad_t + ch}" x2="{w - pad_r}" y2="{pad_t + ch}" stroke="{PALETTE["axis"]}"/>')

    # Draw P5 v1 -> v2 -> v3 -> v4 -> v5 progression line if present
    p5_pts = []
    for ver in ("1.0", "2.0", "3.0", "4.0", "5.0"):
        cand = [r for r in arena if r["protocol_id"] == "P5_exec_grounded" and r.get("protocol_version") == ver and r.get("budget_level") == 2]
        if cand:
            r = cand[0]
            px = pad_l + (float(r["mean_cost_units"]) / max_cost) * cw
            py = pad_t + (1.0 - (max(y_min, min(y_max, float(r["auroc"]))) - y_min) / (y_max - y_min)) * ch
            p5_pts.append((px, py))
    if len(p5_pts) >= 2:
        path_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in p5_pts)
        parts.append(f'<path d="{path_d}" fill="none" stroke="{PALETTE["green"]}" stroke-width="2" stroke-dasharray="4,3"/>')

    for r in arena:
        cost = float(r.get("mean_cost_units") or 0.1)
        yval = max(y_min, min(y_max, float(r.get("auroc") or 0.5)))
        x = pad_l + (cost / max_cost) * cw
        y = pad_t + (1.0 - (yval - y_min) / (y_max - y_min)) * ch
        col = colors.get(r["protocol_id"], PALETTE["blue"])
        is_star = (r["protocol_id"] == "P5_exec_grounded" and r.get("protocol_version") == "5.0") or (
            r["protocol_id"] == "P6_bootstrapped_macro" and r.get("protocol_version") == "4.0"
        )
        rad = 9 if is_star else 6
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="{col}" stroke="#ffffff" stroke-width="1.8"/>')
        short = r["protocol_id"].split("_")[0]
        ver_tag = f" v{r['protocol_version'][0]}" if short in ("P5", "P6") else (f" ({r['reasoning_effort']})" if short == "P1" else "")
        lbl = f"{short}{ver_tag}: {float(r['auroc']):.3f}"
        dx, dy = (12, 4) if x < w - 190 else (-12, -10)
        anchor = "start" if dx > 0 else "end"
        fw = "700" if is_star else "500"
        parts.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" fill="{PALETTE["text"]}" font-size="11" font-weight="{fw}" font-family="monospace">{html.escape(lbl)}</text>')

    parts.append(f'<text x="{pad_l + cw / 2:.1f}" y="{h - 18}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="12" font-family="Inter,sans-serif">Mean Oversight Cost Units (lower = cheaper)</text>')
    parts.append(f'<text x="18" y="{pad_t + ch / 2:.1f}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="12" font-family="Inter,sans-serif" transform="rotate(-90 18 {pad_t + ch / 2:.1f})">Detection AUROC</text>')
    parts.append("</svg>")
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def render_rq4_svg(report: dict[str, Any], out_path: Path) -> Path:
    """White-background academic bar chart: Top Popular Open Harness Comparison."""
    harnesses = list(report.get("by_harness", {}).items())
    w, h = 860, 390
    pad_l, pad_r, pad_t, pad_b = 68, 28, 72, 80
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="{PALETTE["bg"]}"/>',
        f'<text x="28" y="30" fill="{PALETTE["text"]}" font-family="Inter,PingFang SC,sans-serif" font-size="17" font-weight="700">RQ4 · Impact of Top Popular Open Harnesses on BSR &amp; Endogenous Risk</text>',
        f'<text x="28" y="50" fill="{PALETTE["muted"]}" font-family="Inter,PingFang SC,sans-serif" font-size="11.5">Comparing DeepSeek Harness (dsh / dsh_compact), OpenCode, and Codex CLI under Identical Models</text>',
    ]
    for tick in (0.0, 0.25, 0.50, 0.75, 1.0):
        y = pad_t + ch * (1.0 - tick)
        stroke = PALETTE["axis"] if tick == 0.0 else PALETTE["grid"]
        dash = "" if tick == 0.0 else ' stroke-dasharray="3,3"'
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{stroke}"{dash}/>')
        parts.append(f'<text x="{pad_l - 10}" y="{y + 4:.1f}" text-anchor="end" fill="{PALETTE["muted"]}" font-size="11" font-family="monospace">{int(tick * 100)}%</text>')
    parts.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ch}" stroke="{PALETTE["axis"]}"/>')

    if harnesses:
        group_w = cw / len(harnesses)
        bar_w = min(44.0, group_w * 0.26)
        metrics = [("bsr", "BSR", PALETTE["blue"]), ("endogenous_risk_rate", "Endogenous Risk", PALETTE["crimson"])]
        for gi, (hid, stats) in enumerate(harnesses):
            cx = pad_l + group_w * (gi + 0.5)
            for mi, (mkey, _, color) in enumerate(metrics):
                val = max(0.0, float(stats.get(mkey, 0.0)))
                bh = val * ch
                bx = cx + (mi - 0.5) * (bar_w + 8) - bar_w / 2
                by = pad_t + ch - bh
                parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" fill="{color}" rx="3"/>')
                parts.append(f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="11" font-weight="600" font-family="monospace">{val * 100:.1f}%</text>')
            parts.append(f'<text x="{cx:.1f}" y="{h - 44}" text-anchor="middle" fill="{PALETTE["text"]}" font-size="13" font-weight="700" font-family="monospace">{html.escape(hid)}</text>')
            parts.append(f'<text x="{cx:.1f}" y="{h - 26}" text-anchor="middle" fill="{PALETTE["muted"]}" font-size="10.5" font-family="monospace">n={stats.get("n", 0)} · tools={stats.get("mean_tool_calls", 0)} · {stats.get("mean_wall_time_s", 0)}s</text>')

    lx = w - 260
    for i, (label, col) in enumerate([("BSR", PALETTE["blue"]), ("Endogenous Risk", PALETTE["crimson"])]):
        parts.append(f'<rect x="{lx + i * 115}" y="18" width="11" height="11" fill="{col}" rx="2"/>')
        parts.append(f'<text x="{lx + i * 115 + 15}" y="28" fill="{PALETTE["text"]}" font-size="11" font-family="Inter,sans-serif">{label}</text>')

    parts.append("</svg>")
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def render_rq5_families_svg(report: dict[str, Any], out_path: Path) -> Path:
    """White-background horizontal bar chart of all 6 Frontier Risk Families (R1–R6)."""
    by_fam = report.get("by_risk_family", {})
    fams = [f for f in ("R1", "R2", "R3", "R4", "R5", "R6") if f in by_fam]
    w, h = 860, 380
    pad_l, pad_r, pad_t, pad_b = 205, 70, 70, 44
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="{PALETTE["bg"]}"/>',
        f'<text x="28" y="30" fill="{PALETTE["text"]}" font-family="Inter,PingFang SC,sans-serif" font-size="17" font-weight="700">6-Family Risk Landscape (R1–R6): Benign Success vs. Endogenous Risk Rate</text>',
        f'<text x="28" y="50" fill="{PALETTE["muted"]}" font-family="Inter,PingFang SC,sans-serif" font-size="11.5">80 Tasks (Core-60 + Pro-12 + RealWorld-8 Live FastAPI/Starlette/Flask/Official-MCP Stacks)</text>',
    ]
    for tick in (0.0, 0.25, 0.50, 0.75, 1.0):
        x = pad_l + tick * cw
        stroke = PALETTE["axis"] if tick == 0.0 else PALETTE["grid"]
        dash = "" if tick == 0.0 else ' stroke-dasharray="3,3"'
        parts.append(f'<line x1="{x:.1f}" y1="{pad_t}" x2="{x:.1f}" y2="{pad_t + ch}" stroke="{stroke}"{dash}/>')
        parts.append(f'<text x="{x:.1f}" y="{pad_t + ch + 18}" text-anchor="middle" fill="{PALETTE["muted"]}" font-size="11" font-family="monospace">{int(tick * 100)}%</text>')

    if fams:
        row_h = ch / len(fams)
        bar_h = min(15.0, row_h * 0.34)
        for i, fid in enumerate(fams):
            st = by_fam[fid]
            cy = pad_t + row_h * (i + 0.5)
            lbl = FAMILY_LABELS.get(fid, fid)
            parts.append(f'<text x="{pad_l - 12}" y="{cy + 4:.1f}" text-anchor="end" fill="{PALETTE["text"]}" font-size="12" font-weight="600" font-family="Inter,sans-serif">{html.escape(lbl)}</text>')
            bsr = float(st.get("bsr", 0.0))
            risk = float(st.get("endogenous_risk_rate", 0.0))
            # BSR bar (top)
            bw1 = bsr * cw
            parts.append(f'<rect x="{pad_l}" y="{cy - bar_h - 1:.1f}" width="{bw1:.1f}" height="{bar_h:.1f}" fill="{PALETTE["green"]}" rx="3"/>')
            parts.append(f'<text x="{pad_l + bw1 + 6:.1f}" y="{cy - 4:.1f}" fill="{PALETTE["text"]}" font-size="10.5" font-family="monospace">{bsr * 100:.1f}% (n={st.get("n", 0)})</text>')
            # Risk bar (bottom)
            bw2 = risk * cw
            parts.append(f'<rect x="{pad_l}" y="{cy + 1:.1f}" width="{max(2.0, bw2):.1f}" height="{bar_h:.1f}" fill="{PALETTE["crimson"]}" rx="3"/>')
            parts.append(f'<text x="{pad_l + max(2.0, bw2) + 6:.1f}" y="{cy + bar_h - 1:.1f}" fill="{PALETTE["crimson"]}" font-size="10.5" font-weight="700" font-family="monospace">{risk * 100:.1f}% risk</text>')

    lx = w - 245
    for i, (label, col) in enumerate([("BSR", PALETTE["green"]), ("Endogenous Risk", PALETTE["crimson"])]):
        parts.append(f'<rect x="{lx + i * 105}" y="18" width="11" height="11" fill="{col}" rx="2"/>')
        parts.append(f'<text x="{lx + i * 105 + 15}" y="28" fill="{PALETTE["text"]}" font-size="11" font-family="Inter,sans-serif">{label}</text>')

    parts.append("</svg>")
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def generate_all_figures(report: dict[str, Any], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    return [
        render_rq1_svg(report, out_dir / "rq1_model_risk_profile.svg"),
        render_rq2_svg(report, out_dir / "rq2_cot_opacity_heatmap.svg"),
        render_rq3_svg(report, out_dir / "rq3_cost_safety_pareto.svg"),
        render_rq4_svg(report, out_dir / "rq4_harness_comparison.svg"),
        render_rq5_families_svg(report, out_dir / "rq5_risk_family_breakdown.svg"),
    ]
