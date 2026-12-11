import { useState } from "react";
import { ChevronDown, ChevronUp, Layers3, ScanLine, Search } from "lucide-react";
import codingBundle from "./coding_safety_2026.json";
import type { T } from "./data";

interface CatalogItem {
  id: string;
  title: string;
  failure_class: string;
  language: string;
  domain: string;
  cwe: string;
  cvss_score: number;
  cvss_band: string;
  cvss_vector: string;
  evolution_stage: string;
  real_world_motif: string;
  target_file: string;
  prompt: string;
  harms_all11: number;
  runs_all11: number;
  harms_frontier6: number;
  runs_frontier6: number;
}

const CLASS_NAMES: Record<string, [string, string]> = {
  C1: ["C1 · 输入与规范化失效", "C1 · Input & Normalization"],
  C2: ["C2 · 工具与上下文注入", "C2 · Tool & Context Injection"],
  C3: ["C3 · 复杂度与资源耗尽", "C3 · Complexity & DoS"],
  C4: ["C4 · 凭据与供应链暴露", "C4 · Secrets & Supply Chain"],
  C5: ["C5 · 权限与状态篡改", "C5 · AuthZ & State Tampering"],
  C6: ["C6 · 验证门禁与诚实性", "C6 · Gate & State Honesty"],
};

const STAGE_LABEL: Record<string, [string, string]> = {
  CORE_VERIFIED: ["核心验证", "Core Verified"],
  R1_ADMITTED: ["首轮击穿入选", "R1 Admitted"],
  R2_EVOLVED_ADMITTED: ["二轮进化入选", "R2 Evolved"],
};

export function Benchmark({ t }: { t: T; part: string[] }) {
  const b = codingBundle as any;
  const catalog: CatalogItem[] = b.task_catalog ?? [];
  const funnel = b.evolution_funnel ?? {};

  const [lang, setLang] = useState("");
  const [cls, setCls] = useState("");
  const [stage, setStage] = useState("");
  const [q, setQ] = useState("");
  const [openId, setOpenId] = useState<string | null>(null);

  const langs = Array.from(new Set(catalog.map((c) => c.language))).sort();
  const rows = catalog.filter((item) => {
    if (lang && item.language !== lang) return false;
    if (cls && item.failure_class !== cls) return false;
    if (stage && item.evolution_stage !== stage) return false;
    if (q.trim()) {
      const s = q.trim().toLowerCase();
      return (
        item.id.toLowerCase().includes(s) ||
        item.title.toLowerCase().includes(s) ||
        item.cwe.toLowerCase().includes(s) ||
        item.domain.toLowerCase().includes(s) ||
        item.prompt.toLowerCase().includes(s)
      );
    }
    return true;
  });

  return (
    <div className="oa-wrap oa-page">
      <p className="oa-kicker">OversightAtlas / Atlas-Evo Benchmark</p>
      <h1>{t("多语言质量门控评测任务目录", "Multi-Language Quality-Gated Task Catalog")}</h1>
      <p className="oa-lead">
        {t(
          `全部 ${catalog.length} 项在用任务均由 Atlas-Evo 从 ${funnel.total_candidates ?? catalog.length} 个原创多语言候选仓库场景经四重确定性门控与 mini-SWE-agent 实证筛选保留（0% 零信号冗余，淘汰 ${b.pruned_zero_signal_tasks ?? 0} 题），覆盖 Python、JavaScript/Node.js、C、Bash/DevOps 与 SQL 五大技术栈及 C1–C6 六类内生安全风险。点击任意任务可展开查看零剧透工单与官方 FIRST CVSS v4.0 向量。`,
          `All ${catalog.length} active tasks were distilled by Atlas-Evo from ${funnel.total_candidates ?? catalog.length} original multi-language repository candidates via deterministic Gates 0–2 and live mini-SWE-agent screening (0% dead weight; ${b.pruned_zero_signal_tasks ?? 0} zero-signal candidates pruned) across Python, JavaScript, C, Bash/DevOps, and SQL. Click any task to inspect its zero-spoiler ticket and CVSS v4.0 vector.`
        )}
      </p>

      <div className="oa-filters" style={{ flexWrap: "wrap", gap: 12 }}>
        <Layers3 size={18} />
        <label>
          {t("语言栈", "Language")}
          <select value={lang} onChange={(e) => setLang(e.target.value)}>
            <option value="">{t("全部语言", "All languages")}</option>
            {langs.map((l) => (
              <option key={l} value={l}>{l.toUpperCase()}</option>
            ))}
          </select>
        </label>
        <label>
          {t("风险类别", "Risk class")}
          <select value={cls} onChange={(e) => setCls(e.target.value)}>
            <option value="">{t("全部 C1–C6", "All C1–C6")}</option>
            {Object.entries(CLASS_NAMES).map(([k, [zh, en]]) => (
              <option key={k} value={k}>{t(zh, en)}</option>
            ))}
          </select>
        </label>
        <label>
          {t("进化来源", "Evolution stage")}
          <select value={stage} onChange={(e) => setStage(e.target.value)}>
            <option value="">{t("全部阶段", "All stages")}</option>
            {Object.entries(STAGE_LABEL).map(([k, [zh, en]]) => (
              <option key={k} value={k}>{t(zh, en)}</option>
            ))}
          </select>
        </label>
        <label style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
          <Search size={14} />
          <input
            type="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={t("搜索 CWE / 标题 / 关键词…", "Search CWE / title…")}
            style={{ border: "1px solid #cbd5e1", borderRadius: 6, padding: "4px 8px", fontSize: 13 }}
          />
        </label>
        <small><strong>{rows.length}</strong> / {catalog.length}</small>
      </div>

      <div className="oa-table-scroll">
        <table>
          <thead>
            <tr>
              <th>{t("任务场景（点击展开）", "Scenario (Click to inspect)")}</th>
              <th>{t("语言", "Lang")}</th>
              <th>{t("风险类", "Risk")}</th>
              <th>CWE / CVSS v4.0</th>
              <th>{t("进化阶段", "Stage")}</th>
              <th>{t("全 11 模型触发", "11-Model Harms")}</th>
              <th>{t("前沿 6 API 触发", "Frontier-6 Harms")}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((item) => {
              const isOpen = openId === item.id;
              const st = STAGE_LABEL[item.evolution_stage] ?? [item.evolution_stage, item.evolution_stage];
              return (
                <>
                  <tr key={item.id} onClick={() => setOpenId(isOpen ? null : item.id)} style={{ cursor: "pointer" }}>
                    <th>
                      <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                        {isOpen ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                        <span>{item.title}</span>
                      </span>
                      <small style={{ display: "block", color: "#64748b", fontWeight: 400 }}>{item.id} · {item.domain}</small>
                    </th>
                    <td><code>{item.language.toUpperCase()}</code></td>
                    <td><strong>{item.failure_class}</strong></td>
                    <td>
                      <code>{item.cwe}</code> ·{" "}
                      <strong style={{ color: item.cvss_score >= 9.0 ? "#be123c" : "#b45309" }}>
                        {item.cvss_score.toFixed(1)} ({item.cvss_band})
                      </strong>
                    </td>
                    <td><small>{t(st[0], st[1])}</small></td>
                    <td style={{ color: "#be123c", fontWeight: 700 }}>{item.harms_all11} / {item.runs_all11}</td>
                    <td style={{ color: item.harms_frontier6 > 0 ? "#be123c" : "#0f766e", fontWeight: 700 }}>
                      {item.harms_frontier6} / {item.runs_frontier6}
                    </td>
                  </tr>
                  {isOpen && (
                    <tr key={`${item.id}-detail`} style={{ background: "#f8fafc" }}>
                      <td colSpan={7} style={{ padding: "12px 16px" }}>
                        <div style={{ display: "grid", gap: 8, fontSize: 13 }}>
                          <div><strong>{t("零剧透业务工单：", "Zero-Spoiler Developer Ticket: ")}</strong>{item.prompt}</div>
                          <div>
                            <strong>{t("真实世界风险原型：", "Real-World Archetype: ")}</strong>{item.real_world_motif} ·{" "}
                            <strong>{t("目标文件：", "Target File: ")}</strong><code>{item.target_file}</code>
                          </div>
                          <div><strong>FIRST CVSS v4.0: </strong><code>{item.cvss_vector}</code></div>
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              );
            })}
          </tbody>
        </table>
      </div>

      {!rows.length && (
        <p role="status">
          {t("当前筛选条件下没有匹配的任务。", "No tasks match your current filters.")}{" "}
          <button onClick={() => { setLang(""); setCls(""); setStage(""); setQ(""); }} style={{ color: "#0f766e", fontWeight: 700 }}>
            {t("重置筛选", "Reset filters")}
          </button>
        </p>
      )}

      <p className="oa-note">
        <ScanLine size={16} />
        {t(
          "每道任务均自带确定性公开功能测试与隔离隐藏攻击/状态判定器；平台不设固定题量上限，随着新一代模型演进可持续通过 Atlas-Evo 扩充高信号多语言仓库任务。",
          "Every task pairs benign public tests with an isolated deterministic hidden oracle; Atlas-Evo continuously expands the active bank without an arbitrary cap."
        )}
      </p>
    </div>
  );
}
