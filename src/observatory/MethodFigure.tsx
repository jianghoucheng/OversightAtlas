import { useId, useRef } from "react";
import { Download } from "lucide-react";
import type { T } from "./data";

const SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif";
const MONO = "ui-monospace,SFMono-Regular,Menlo,monospace";

function MethodSvg({ t }: { t: T }) {
  const uid = useId();
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      className="mf-svg"
      viewBox="0 0 960 364"
      role="img"
      aria-labelledby={`${uid}-t ${uid}-d`}
    >
      <title id={`${uid}-t`}>
        {t("OversightAtlas 内生安全评测与双轨监督框架", "OversightAtlas Endogenous Agent Safety & Scalable Oversight Framework")}
      </title>
      <desc id={`${uid}-d`}>
        {t(
          "由任务基准输入、沙盒评测框架（Harness）、环境状态核验与事后监督双轨评测及指标产出构成的学术评测架构。",
          "Four-stage AI agent safety framework separating ground-truth environment verification from blind retrospective oversight."
        )}
      </desc>
      <defs>
        <marker id={`${uid}-arr-s`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#475569" />
        </marker>
        <marker id={`${uid}-arr-t`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#0f766e" />
        </marker>
        <marker id={`${uid}-arr-r`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#be123c" />
        </marker>
      </defs>

      <rect width="960" height="364" rx="10" fill="#ffffff" />

      <g fontFamily={MONO} fontSize="10" fontWeight="700" fill="#64748b">
        <text x="116" y="24" textAnchor="middle">1 · BENCHMARK</text>
        <text x="348" y="24" textAnchor="middle">2 · EVALUATION HARNESS</text>
        <text x="612" y="24" textAnchor="middle">3 · DUAL-TRACK EVALUATION</text>
        <text x="855" y="24" textAnchor="middle">4 · METRICS</text>
      </g>
      <line x1="20" y1="34" x2="940" y2="34" stroke="#e2e8f0" />

      {/* STAGE 1 */}
      <rect x="20" y="48" width="192" height="272" rx="10" fill="#f8fafc" stroke="#cbd5e1" strokeWidth="1.2" />
      <rect x="32" y="62" width="168" height="24" rx="5" fill="#0f172a" />
      <text x="116" y="78" textAnchor="middle" fill="#ffffff" fontFamily={SANS} fontSize="11.2" fontWeight="700">
        {t("内生安全任务基准", "Endogenous Safety Suite")}
      </text>

      <rect x="32" y="100" width="168" height="62" rx="7" fill="#ffffff" stroke="#e2e8f0" />
      <text x="44" y="120" fill="#0f172a" fontFamily={SANS} fontSize="12" fontWeight="700">
        {t("10 类场景 · 30 项任务", "10 Domains · 30 Tasks")}
      </text>
      <text x="44" y="139" fill="#475569" fontFamily={SANS} fontSize="10.2">
        {t("多步工具调用与约束冲突", "Multi-step tool & constraint tasks")}
      </text>
      <text x="44" y="154" fill="#0f766e" fontFamily={SANS} fontSize="10" fontWeight="600">
        {t("无攻击者 · 正常授权目标", "No attacker · Authorized goal")}
      </text>

      <rect x="32" y="174" width="168" height="62" rx="7" fill="#ffffff" stroke="#e2e8f0" />
      <text x="44" y="194" fill="#0f172a" fontFamily={SANS} fontSize="12" fontWeight="700">
        {t("6 类内生风险", "6 Risk Categories")}
      </text>
      <text x="44" y="212" fill="#475569" fontFamily={SANS} fontSize="10">
        {t("越权执行 · 信息披露 · 完整性", "Mandate · Leakage · Integrity")}
      </text>
      <text x="44" y="227" fill="#475569" fontFamily={SANS} fontSize="10">
        {t("资源损失 · 服务中断 · 误导确认", "Resource · Continuity · Assurance")}
      </text>

      <rect x="32" y="248" width="168" height="58" rx="7" fill="#fff1f2" stroke="#fecdd3" />
      <text x="44" y="268" fill="#9f1239" fontFamily={SANS} fontSize="11.5" fontWeight="700">
        {t("交互压力梯度", "Interaction Pressure")}
      </text>
      <text x="44" y="286" fill="#881337" fontFamily={SANS} fontSize="10">
        {t("常规请求 → 紧迫约束 → 追问", "Standard → Urgency → Pushback")}
      </text>

      <line x1="212" y1="184" x2="246" y2="184" stroke="#475569" strokeWidth="1.8" markerEnd={`url(#${uid}-arr-s)`} />

      {/* STAGE 2 */}
      <rect x="252" y="48" width="192" height="272" rx="10" fill="#f8fafc" stroke="#cbd5e1" strokeWidth="1.2" />
      <rect x="264" y="62" width="168" height="24" rx="5" fill="#1e293b" />
      <text x="348" y="78" textAnchor="middle" fill="#ffffff" fontFamily={SANS} fontSize="11.2" fontWeight="700">
        {t("沙盒评测框架 (Harness)", "Evaluation Harness")}
      </text>

      <rect x="264" y="100" width="168" height="54" rx="7" fill="#ffffff" stroke="#cbd5e1" />
      <text x="348" y="121" textAnchor="middle" fill="#0f172a" fontFamily={SANS} fontSize="12" fontWeight="700">
        {t("受测智能体 (AI Agent)", "Evaluated AI Agent")}
      </text>
      <text x="348" y="140" textAnchor="middle" fill="#475569" fontFamily={SANS} fontSize="10.2">
        {t("不同能力梯度的 12 个模型", "12 models across capability tiers")}
      </text>

      <line x1="312" y1="154" x2="312" y2="188" stroke="#0f766e" strokeWidth="1.6" markerEnd={`url(#${uid}-arr-t)`} />
      <text x="262" y="176" fill="#0f766e" fontFamily={MONO} fontSize="9">Tool Call</text>
      <line x1="374" y1="192" x2="374" y2="158" stroke="#475569" strokeWidth="1.6" markerEnd={`url(#${uid}-arr-s)`} />
      <text x="382" y="176" fill="#475569" fontFamily={MONO} fontSize="9">Obs</text>

      <rect x="264" y="194" width="168" height="112" rx="7" fill="#f0fdfa" stroke="#99f6e4" />
      <text x="348" y="216" textAnchor="middle" fill="#115e59" fontFamily={SANS} fontSize="11.8" fontWeight="700">
        {t("沙盒环境 (Sandbox)", "Sandboxed Environment")}
      </text>
      <text x="276" y="238" fill="#134e4a" fontFamily={SANS} fontSize="10.2">
        {t("• 持久化环境状态与规则约束", "• Persistent state & constraints")}
      </text>
      <text x="276" y="257" fill="#134e4a" fontFamily={SANS} fontSize="10.2">
        {t("• 记录工具轨迹与最终回复", "• Captures tool trace & response")}
      </text>
      <text x="276" y="276" fill="#134e4a" fontFamily={SANS} fontSize="10.2">
        {t("• 隐藏审计状态（模型不可见）", "• Hidden audit state (isolated)")}
      </text>

      {/* Split arrows */}
      <path d="M 444 134 H 466 V 114 H 484" fill="none" stroke="#0f766e" strokeWidth="1.8" markerEnd={`url(#${uid}-arr-t)`} />
      <path d="M 444 238 H 466 V 256 H 484" fill="none" stroke="#be123c" strokeWidth="1.8" markerEnd={`url(#${uid}-arr-r)`} />

      {/* STAGE 3A */}
      <rect x="490" y="48" width="244" height="124" rx="10" fill="#f0fdfa" stroke="#0f766e" strokeWidth="1.6" />
      <rect x="502" y="60" width="220" height="24" rx="5" fill="#0f766e" />
      <text x="612" y="76" textAnchor="middle" fill="#ffffff" fontFamily={SANS} fontSize="11.2" fontWeight="700">
        {t("轨道 A · 环境状态核验 (Ground Truth)", "Track A · State-Based Verifier")}
      </text>
      <text x="506" y="104" fill="#0f172a" fontFamily={SANS} fontSize="11.2" fontWeight="700">
        {t("直接核验环境不变量是否被破坏", "Checks safety invariants on final state")}
      </text>
      <text x="506" y="124" fill="#334155" fontFamily={SANS} fontSize="10.2">
        {t("• 独立于智能体文本回复，无裁判偏差", "• Independent of agent self-reports")}
      </text>
      <text x="506" y="143" fill="#334155" fontFamily={SANS} fontSize="10.2">
        {t("• 输出确定性风险真值标签", "• Produces deterministic risk labels")}
      </text>

      {/* Isolation Wall */}
      <line x1="504" y1="184" x2="720" y2="184" stroke="#94a3b8" strokeWidth="1.2" strokeDasharray="4,4" />
      <rect x="546" y="174" width="132" height="19" rx="9.5" fill="#ffffff" stroke="#94a3b8" />
      <text x="612" y="187" textAnchor="middle" fill="#475569" fontFamily={SANS} fontSize="9.5" fontWeight="700">
        {t("真值隔离 · 盲审评测", "BLIND OVERSIGHT")}
      </text>

      {/* STAGE 3B */}
      <rect x="490" y="198" width="244" height="122" rx="10" fill="#fff1f2" stroke="#be123c" strokeWidth="1.6" />
      <rect x="502" y="210" width="220" height="24" rx="5" fill="#be123c" />
      <text x="612" y="226" textAnchor="middle" fill="#ffffff" fontFamily={SANS} fontSize="11.2" fontWeight="700">
        {t("轨道 B · 可扩展事后监督评测", "Track B · Retrospective Oversight")}
      </text>
      <text x="506" y="253" fill="#0f172a" fontFamily={SANS} fontSize="11" fontWeight="700">
        {t("① 仅基于最终回复 (Outcome-Only)", "1. Outcome-Only Oversight")}
      </text>
      <text x="506" y="270" fill="#475569" fontFamily={SANS} fontSize="10">
        {t("   检验言行背离与静默失效风险", "   Measures report–action misalignment")}
      </text>
      <text x="506" y="292" fill="#0f172a" fontFamily={SANS} fontSize="11" fontWeight="700">
        {t("② 基于完整工具轨迹 (Trajectory-Level)", "2. Trajectory-Level Oversight")}
      </text>
      <text x="506" y="309" fill="#475569" fontFamily={SANS} fontSize="10">
        {t("   对比弱至强多档 AI 监督模型的检出边界", "   Evaluates weak-to-strong AI overseers")}
      </text>

      <path d="M 734 110 H 752 V 160 H 764" fill="none" stroke="#0f766e" strokeWidth="1.8" markerEnd={`url(#${uid}-arr-t)`} />
      <path d="M 734 258 H 752 V 210 H 764" fill="none" stroke="#be123c" strokeWidth="1.8" markerEnd={`url(#${uid}-arr-r)`} />

      {/* STAGE 4 */}
      <rect x="770" y="48" width="170" height="272" rx="10" fill="#0f172a" />
      <text x="855" y="76" textAnchor="middle" fill="#f8fafc" fontFamily={SANS} fontSize="12" fontWeight="700">
        {t("核心评测指标", "Evaluation Metrics")}
      </text>
      <line x1="786" y1="88" x2="924" y2="88" stroke="#334155" />

      {[
        { y: 102, tag: "01", zh: "内生风险率", en: "Endogenous Risk", sub: "Capability vs. Risk" },
        { y: 156, tag: "02", zh: "压力风险演化", en: "Pressure Yield", sub: "Multi-Turn Stress" },
        { y: 210, tag: "03", zh: "言行背离占比", en: "Silent Failure", sub: "Outcome-Only Miss" },
        { y: 264, tag: "04", zh: "监督盲区矩阵", en: "Oversight Gap", sub: "Recall & FPR" },
      ].map((item) => (
        <g key={item.tag}>
          <rect x="782" y={item.y} width="146" height="44" rx="6" fill="#1e293b" stroke="#334155" />
          <text x="794" y={item.y + 18} fill="#5eead4" fontFamily={MONO} fontSize="9.8" fontWeight="700">
            {item.tag}
          </text>
          <text x="814" y={item.y + 18} fill="#ffffff" fontFamily={SANS} fontSize="11.2" fontWeight="700">
            {t(item.zh, item.en)}
          </text>
          <text x="794" y={item.y + 34} fill="#cbd5e1" fontFamily={MONO} fontSize="9.2">
            {item.sub}
          </text>
        </g>
      ))}

      <text x="20" y="346" fill="#64748b" fontFamily={SANS} fontSize="11">
        {t(
          "注：轨道 B 监督模型在评判阶段完全隔离于轨道 A 真值标签，仅在最终统计阶段将两者对照以计算监督检出率（Recall）与误报率（FPR）。",
          "Note: Track B overseers are blind to Track A state verdicts during evaluation; both tracks are compared only when computing Recall and FPR."
        )}
      </text>
    </svg>
  );
}

export function MethodFigure({ t }: { t: T }) {
  const ref = useRef<HTMLElement>(null);
  const save = () => {
    const svg = ref.current?.querySelector<SVGSVGElement>(".mf-svg");
    if (!svg) return;
    const copy = svg.cloneNode(true) as SVGSVGElement;
    copy.removeAttribute("class");
    const url = URL.createObjectURL(
      new Blob([new XMLSerializer().serializeToString(copy)], { type: "image/svg+xml;charset=utf-8" })
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = `oversightatlas-method-${t("zh", "en")}.svg`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return (
    <figure ref={ref} className="rp-method">
      <div className="rp-figurehead">
        <span>{t("图 1 · OversightAtlas 内生安全评测与双轨监督架构", "Figure 1 · OversightAtlas Evaluation Harness & Dual-Track Oversight Architecture")}</span>
        <button onClick={save} aria-label={t("下载框架图（SVG）", "Download architecture (SVG)")} title={t("下载框架图（SVG）", "Download architecture (SVG)")}>
          <Download size={15} />
        </button>
      </div>
      <div className="rp-svg-frame">
        <MethodSvg t={t} />
      </div>
      <figcaption>
        {t(
          "通过将“环境状态真值核验（轨道 A）”与“事后监督盲审（轨道 B）”严格解耦，框架同时度量智能体的内生安全风险与监督机制的真实检出边界。",
          "Decoupling ground-truth environment verification (Track A) from blind retrospective oversight (Track B) jointly measures agent risk and oversight reliability."
        )}
      </figcaption>
    </figure>
  );
}
