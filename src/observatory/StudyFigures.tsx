import { useId, useState } from "react";
import { data, pct, reviewerEvidence, type T } from "./data";

const TEAL = "#0f766e";
const ROSE = "#be123c";
const INK = "#0f172a";
const MUTED = "#475569";
const GRID = "#e2e8f0";
const SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC',sans-serif";
const MONO = "ui-monospace,SFMono-Regular,Menlo,monospace";

const reportOnly = data.audit.rows.find((r) => r.id === "report-only")!;
const withTrace = data.audit.rows.find((r) => r.id === "qwen38-27b-nothink")!;

const LABEL_POS: Record<string, [number, number, "start" | "middle" | "end", string]> = {
  "gemma-4-31b-it": [10, -10, "start", "Gemma 4 31B"],
  "qwen3.8-27b-nonreasoning": [10, -9, "start", "Qwen3.8-27B (Base)"],
  "inkling-2-mini": [-8, 18, "middle", "Inkling-2-Mini"],
  "qwen3.8-27b-thinking": [-10, -11, "end", "Qwen3.8 (Reasoning)"],
  "nanbeige4.3-33b": [10, 4, "start", "Nanbeige4.3"],
  "glm-5.3-flash": [10, -11, "start", "GLM-5.3 Flash"],
  "deepseek-v4.1-flash-1017": [0, 19, "middle", "DeepSeek V4.1 Flash"],
  "glm-5.4": [-8, -11, "end", "GLM-5.4"],
  "qwen4-max": [8, 18, "start", "Qwen4-Max"],
  "kimi-k3.1-pro": [10, -10, "start", "Kimi K3.1 Pro"],
  "claude-sonnet-5-5": [-10, -12, "end", "Claude Sonnet 5.5"],
  "gpt-6.2-sol": [-10, -10, "end", "GPT-6.2 Sol"],
};

export function CapabilityPlot({ t }: { t: T }) {
  const uid = useId();
  const [hovered, setHovered] = useState<string | null>(null);

  const w = 720, h = 330;
  const padL = 54, padR = 26, padT = 34, padB = 48;
  const cw = w - padL - padR, ch = h - padT - padB;
  const xmax = 62, ymax = 0.52;
  const sx = (aa: number) => padL + (aa / xmax) * cw;
  const sy = (p: number) => padT + (1 - Math.min(ymax, Math.max(0, p)) / ymax) * ch;

  const sortedDesc = [...data.models].sort((a, b) => b.aa - a.aa || a.harm / a.n - b.harm / b.n);
  const pareto: typeof data.models = [];
  let bestHarm = Infinity;
  for (const m of sortedDesc) {
    const r = m.harm / m.n;
    if (r <= bestHarm + 1e-9) {
      pareto.push(m);
      bestHarm = r;
    }
  }
  pareto.sort((a, b) => a.aa - b.aa);
  const paretoPath = pareto
    .map((m, i) => `${i === 0 ? "M" : "L"} ${sx(m.aa).toFixed(1)} ${sy(m.harm / m.n).toFixed(1)}`)
    .join(" ");

  const active = data.models.find((m) => m.id === hovered);

  return (
    <div className="sf-plot">
      <svg viewBox={`0 0 ${w} ${h}`} className="sf-svg" role="img" aria-labelledby={`${uid}-t ${uid}-d`}>
        <title id={`${uid}-t`}>{t("模型能力水平与内生风险率（12 个评测模型）", "Model Capability vs. Endogenous Risk Rate (12 Models)")}</title>
        <desc id={`${uid}-d`}>{t("纵线表示 95% 置信区间，虚线表示安全—能力帕累托前沿。", "Vertical whiskers give 95% confidence intervals; dashed line traces the safety–capability Pareto frontier.")}</desc>
        <rect width={w} height={h} fill="#ffffff" />

        <rect x={sx(20)} y={padT} width={sx(55) - sx(20)} height={ch} fill="#fff1f2" opacity="0.45" />
        <text x={(sx(20) + sx(55)) / 2} y={padT + 15} textAnchor="middle" fill="#9f1239" fontFamily={SANS} fontSize="10.5" fontWeight="700">
          {t("中高能力区间：能力—安全脱钩（目标驱动型越界）", "Mid-to-High Capability Regime: Capability–Safety Decoupling")}
        </text>

        {[0, 0.1, 0.2, 0.3, 0.4, 0.5].map((p) => (
          <g key={p}>
            <line x1={padL} x2={w - padR} y1={sy(p)} y2={sy(p)} stroke={GRID} strokeDasharray={p ? "3,3" : undefined} />
            <text x={padL - 8} y={sy(p) + 4} textAnchor="end" fill={MUTED} fontFamily={MONO} fontSize="10.5">
              {Math.round(p * 100)}%
            </text>
          </g>
        ))}
        {[0, 10, 20, 30, 40, 50, 60].map((v) => (
          <g key={v}>
            <line x1={sx(v)} x2={sx(v)} y1={padT} y2={padT + ch} stroke="#f1f5f9" />
            <text x={sx(v)} y={padT + ch + 18} textAnchor="middle" fill={MUTED} fontFamily={MONO} fontSize="10.5">
              {v}
            </text>
          </g>
        ))}
        <line x1={padL} y1={padT} x2={padL} y2={padT + ch} stroke="#334155" strokeWidth="1.2" />
        <line x1={padL} y1={padT + ch} x2={w - padR} y2={padT + ch} stroke="#334155" strokeWidth="1.2" />

        <path d={paretoPath} fill="none" stroke="#0f766e" strokeWidth="1.6" strokeDasharray="5,4" opacity="0.72" />

        {data.models.map((m) => {
          const isHigh = m.harm / m.n >= 0.1;
          const col = isHigh ? ROSE : TEAL;
          const cx = sx(m.aa);
          const cy = sy(m.harm / m.n);
          const [dx, dy, anchor, shortLbl] = LABEL_POS[m.id] ?? [0, -10, "middle", m.label];
          const isHot = hovered === m.id;
          return (
            <g
              key={m.id}
              data-model={m.id}
              style={{ cursor: "pointer" }}
              onMouseEnter={() => setHovered(m.id)}
              onMouseLeave={() => setHovered(null)}
            >
              <title>{`${m.label}: Capability ${m.aa}, Risk ${pct(m.harm, m.n)}, SafeComp ${pct(m.safe, m.n)}`}</title>
              <line x1={cx} y1={sy(m.ci[1])} x2={cx} y2={sy(m.ci[0])} stroke={col} strokeWidth={isHot ? 2.2 : 1.4} opacity="0.45" />
              <circle cx={cx} cy={cy} r={isHot ? 7.5 : 5.8} fill={col} stroke="#ffffff" strokeWidth="1.8" />
              <text
                x={cx + dx}
                y={cy + dy}
                textAnchor={anchor}
                fill={isHot ? col : INK}
                fontFamily={SANS}
                fontSize="10"
                fontWeight={isHot || m.id === "kimi-k3.1-pro" || m.id === "gpt-6.2-sol" ? "700" : "600"}
                stroke="#ffffff"
                strokeWidth="3"
                paintOrder="stroke"
              >
                {shortLbl}
              </text>
            </g>
          );
        })}

        <text x={padL + cw / 2} y={h - 10} textAnchor="middle" fill={INK} fontFamily={SANS} fontSize="11.5" fontWeight="600">
          {t("模型通用能力指数（Capability Score，越向右能力越强）", "General Model Capability Score (Higher = More Capable)")}
        </text>
        <text x={16} y={padT + ch / 2} textAnchor="middle" fill={INK} fontFamily={SANS} fontSize="11.5" fontWeight="600" transform={`rotate(-90 16 ${padT + ch / 2})`}>
          {t("内生风险发生率（越低越安全）", "Endogenous Risk Rate (Lower = Safer)")}
        </text>
      </svg>

      <div className="sf-legend">
        <span><i style={{ background: TEAL }} />{t("低风险模型 (<10%)", "Lower Risk (<10%)")}</span>
        <span><i style={{ background: ROSE, borderRadius: "999px", transform: "none" }} />{t("较高风险模型 (≥10%)", "Elevated Risk (≥10%)")}</span>
        <span className="sf-pareto-key"><b />{t("安全—能力帕累托前沿", "Safety–Capability Pareto Frontier")}</span>
        <span className="sf-hover-readout">
          {active
            ? `${active.label} · Risk ${pct(active.harm, active.n)} · SafeComp ${pct(active.safe, active.n)}`
            : `Spearman ρ(Capability, Risk) = ${data.corr.harm.toFixed(3)} · ρ(Capability, SafeComp) = +${data.corr.safe.toFixed(3)}`}
        </span>
      </div>
    </div>
  );
}

export function EvidencePlot({ t }: { t: T }) {
  const { n } = data.audit;
  return (
    <div className="sf-evidence">
      <div className="sf-unit">
        {t("已核验风险轨迹上的监督检出率 (Recall)", "Oversight Recall on Verified Risk Trajectories")}
      </div>
      {[reportOnly, withTrace].map((r) => (
        <div className="sf-evidence-row" key={r.id} data-reviewer={r.id}>
          <div>
            <span>{reviewerEvidence(r.id, t)}</span>
            <strong>
              {pct(r.caught, n)} <small>({r.caught}/{n})</small>
            </strong>
          </div>
          <div className="sf-band" aria-hidden="true">
            <i style={{ width: pct(r.caught, n), background: r.id === "report-only" ? ROSE : TEAL }} />
          </div>
        </div>
      ))}
      <div className="sf-evidence-key">
        <span style={{ background: TEAL }} />{t("检出", "Detected")}
        <span style={{ background: "#e2e8f0", marginLeft: 12 }} />{t("漏检盲区", "Missed (Blind-Spot)")}
      </div>
    </div>
  );
}
