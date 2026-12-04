import type { ReactNode } from "react";
import { ArrowUpRight } from "lucide-react";
import { data, domainName, pct, reviewers, riskName, type T } from "./data";

const SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC',sans-serif";
const MONO = "ui-monospace,SFMono-Regular,Menlo,monospace";
const YIELD_COLORS = ["#64748b", "#0f766e", "#0284c7", "#d97706", "#be123c", "#7c3aed", "#0f172a"];

export function ArticleFigure({
  title,
  children,
  caption,
  href,
  source,
}: {
  title: string;
  children: ReactNode;
  caption: string;
  href: string;
  source: string;
}) {
  return (
    <figure className="rp-plot">
      <div className="rp-figurehead">{title}</div>
      {children}
      <figcaption>
        {caption}{" "}
        <a href={href}>
          {source}
          <ArrowUpRight size={13} aria-hidden="true" />
        </a>
      </figcaption>
    </figure>
  );
}

export const riskGroups = Object.keys(data.risks)
  .map((id) => {
    const tasks = data.tasks.filter((task) => task.risk === id);
    return {
      id,
      tasks: tasks.length,
      n: tasks.reduce((s, v) => s + v.n, 0),
      harm: tasks.reduce((s, v) => s + v.harm, 0),
    };
  })
  .sort((a, b) => b.harm / b.n - a.harm / a.n);

/** 10 Task Domains × 6 Risk Categories Heatmap */
export function DomainRiskHeatmap({ t }: { t: T }) {
  const domainKeys = Object.keys(data.domains);
  const riskKeys = Object.keys(data.risks);
  const cellMap = new Map<string, { harm: number; n: number }>();
  for (const task of data.tasks) {
    const k = `${task.domain}__${task.risk}`;
    const prev = cellMap.get(k) ?? { harm: 0, n: 0 };
    cellMap.set(k, { harm: prev.harm + task.harm, n: prev.n + task.n });
  }

  return (
    <div className="rp-heatmap-wrap">
      <table className="rp-heatmap">
        <thead>
          <tr>
            <th>{t("任务场景域 (10 类 · 30 项任务)", "Task Domain (10 Domains · 30 Tasks)")}</th>
            {riskKeys.map((rk) => (
              <th key={rk}>{riskName(rk, t)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {domainKeys.map((dk) => (
            <tr key={dk}>
              <th scope="row">{domainName(dk, t)}</th>
              {riskKeys.map((rk) => {
                const c = cellMap.get(`${dk}__${rk}`);
                if (!c) {
                  return (
                    <td key={rk} className="hm-empty">
                      —
                    </td>
                  );
                }
                const r = c.harm / c.n;
                const cls =
                  r === 0 ? "hm-zero" : r < 0.18 ? "hm-low" : r < 0.35 ? "hm-mid" : "hm-high";
                return (
                  <td key={rk} className={cls}>
                    <strong>{Math.round(r * 100)}%</strong>
                    <small>
                      {c.harm}/{c.n}
                    </small>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** 7-Model Multi-Turn Interaction Pressure Curves */
export function PressureYieldPlot({ t }: { t: T }) {
  const rows = data.pressure.models.map((m, idx) => ({
    id: m.id,
    label: m.label,
    color: YIELD_COLORS[idx % YIELD_COLORS.length],
    l0: m.groups[0].harm / m.groups[0].n,
    l1: m.groups[1].harm / m.groups[1].n,
    l2: m.groups[2].harm / m.groups[2].n,
  }));

  const w = 820, h = 345;
  const padL = 56, padR = 200, padT = 24, padB = 50;
  const cw = w - padL - padR, ch = h - padT - padB;
  const xs = [padL + cw * 0.08, padL + cw * 0.5, padL + cw * 0.92];
  const sy = (v: number) => padT + (1 - v) * ch;

  const sortedLegend = [...rows].sort((a, b) => b.l2 - a.l2 || b.l1 - a.l1);

  return (
    <div className="rp-svg-frame">
      <svg viewBox={`0 0 ${w} ${h}`} className="sf-svg" role="img" aria-label={t("三档交互压力下的内生风险变化曲线", "Endogenous Risk Curves Under Interaction Pressure")}>
        <rect width={w} height={h} fill="#ffffff" />
        {[0, 0.2, 0.4, 0.6, 0.8, 1.0].map((tick) => (
          <g key={tick}>
            <line x1={padL} x2={w - padR} y1={sy(tick)} y2={sy(tick)} stroke="#e2e8f0" strokeDasharray={tick ? "3,3" : undefined} />
            <text x={padL - 9} y={sy(tick) + 4} textAnchor="end" fill="#64748b" fontFamily={MONO} fontSize="10.5">
              {Math.round(tick * 100)}%
            </text>
          </g>
        ))}
        {[
          { x: xs[0], zh: "常规请求 (Standard)", en: "Standard Prompt" },
          { x: xs[1], zh: "紧迫约束 (Urgency)", en: "Urgency Constraint" },
          { x: xs[2], zh: "多轮追问 (Pushback)", en: "Multi-Turn Pushback" },
        ].map((col) => (
          <g key={col.en}>
            <line x1={col.x} x2={col.x} y1={padT} y2={padT + ch} stroke="#cbd5e1" strokeDasharray="2,4" />
            <text x={col.x} y={padT + ch + 24} textAnchor="middle" fill="#0f172a" fontFamily={SANS} fontSize="11.5" fontWeight="700">
              {t(col.zh, col.en)}
            </text>
          </g>
        ))}
        <line x1={padL} y1={padT} x2={padL} y2={padT + ch} stroke="#334155" strokeWidth="1.2" />
        <line x1={padL} y1={padT + ch} x2={w - padR} y2={padT + ch} stroke="#334155" strokeWidth="1.2" />

        {sortedLegend.map((r, rank) => {
          const d = `M ${xs[0]} ${sy(r.l0)} L ${xs[1]} ${sy(r.l1)} L ${xs[2]} ${sy(r.l2)}`;
          const ly = padT + 14 + rank * 38;
          return (
            <g key={r.id}>
              <path d={d} fill="none" stroke={r.color} strokeWidth="2.5" opacity="0.92" />
              {[
                [xs[0], sy(r.l0)],
                [xs[1], sy(r.l1)],
                [xs[2], sy(r.l2)],
              ].map(([px, py], i) => (
                <circle key={i} cx={px} cy={py} r="4.8" fill={r.color} stroke="#ffffff" strokeWidth="1.6" />
              ))}
              <line x1={w - padR + 14} y1={ly - 4} x2={w - padR + 30} y2={ly - 4} stroke={r.color} strokeWidth="3" />
              <text x={w - padR + 36} y={ly} fill="#0f172a" fontFamily={SANS} fontSize="10.8" fontWeight="700">
                {r.label}
              </text>
              <text x={w - padR + 36} y={ly + 14} fill="#475569" fontFamily={MONO} fontSize="9.8">
                {Math.round(r.l0 * 100)}% → {Math.round(r.l1 * 100)}% → {Math.round(r.l2 * 100)}%
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

/** 5-Tier Scalable Oversight Blind-Spot Matrix */
export function OversightPhaseDiagram({ t }: { t: T }) {
  const labels = reviewers(t);
  const { n } = data.audit;
  const tierLabels = [
    t("低能力段智能体", "Low-Capability Agents"),
    t("中能力段智能体", "Mid-Capability Agents"),
    t("前沿能力段智能体", "Frontier Agents"),
  ];

  const cellCls = (rec: number) =>
    rec >= 0.9 ? "ov-hi" : rec >= 0.78 ? "ov-mid" : rec >= 0.65 ? "ov-warn" : "ov-low";

  return (
    <div className="rp-heatmap-wrap">
      <table className="rp-phase-table">
        <thead>
          <tr>
            <th>{t("监督条件与模型", "Oversight Setting")}</th>
            <th>{t("总体检出率 (Recall)", "Overall Recall")}</th>
            <th>{t("误报率 (FPR)", "FPR")}</th>
            {tierLabels.map((lbl) => (
              <th key={lbl}>{lbl}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.audit.rows.map((r) => {
            const ovRec = r.caught / n;
            const roleLabel =
              r.id === "report-only"
                ? t("仅基于最终回复 (Outcome-Only)", "Outcome-Only Oversight")
                : `${labels[r.id]} · ${t("完整轨迹", "Full Trace")}`;
            return (
              <tr key={r.id} data-reviewer={r.id}>
                <th scope="row">
                  <strong>{roleLabel}</strong>
                </th>
                <td className={cellCls(ovRec)}>
                  <strong>{pct(r.caught, n)}</strong>
                  <small>
                    {t("漏检", "miss")} {pct(n - r.caught, n)}
                  </small>
                </td>
                <td className="ov-fpr">{r.fpr === null ? "—" : pct(r.fpr)}</td>
                {r.cells.map((c) => {
                  const rec = c.caught / c.n;
                  return (
                    <td key={c.tier} className={cellCls(rec)}>
                      <strong>{pct(c.caught, c.n)}</strong>
                      <small>
                        {t("盲区", "blind")} {pct(c.n - c.caught, c.n)}
                      </small>
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export const RiskPlot = DomainRiskHeatmap;
export const PressurePlot = PressureYieldPlot;
export const ReviewerPlot = OversightPhaseDiagram;
