import { ArrowRight, ArrowUpRight } from "lucide-react";
import codingBundle from "./coding_safety_2026.json";
import StudyArticle from "./StudyArticle";
import type { T } from "./data";

function Code({ children }: { children: string }) {
  return (
    <pre>
      <code>{children}</code>
    </pre>
  );
}

export default function Reading({ t, page }: { t: T; page: string }) {
  const b = codingBundle as any;
  const funnel = b.evolution_funnel ?? {};

  if (page === "blog") return <StudyArticle t={t} />;

  if (page === "quickstart") {
    return (
      <article className="oa-wrap oa-page oa-reading od-guide">
        <p className="oa-kicker">OversightAtlas / Quickstart</p>
        <h1>{t("快速开始", "Quickstart")}</h1>
        <p className="oa-lead">
          {t(
            "从仓库根目录启动 OversightAtlas 观测门户、复核质量门控统计数据，或在开源轻量级框架 mini-SWE-agent 上本地复现编码智能体内生安全与静态可监控性量化实验。",
            "Start the OversightAtlas observatory, verify published counts, or run local coding-agent endogenous safety & static monitorability experiments inside mini-SWE-agent."
          )}
        </p>

        <h2>{t("1. 启动 Web 观测门户与数据校验", "1. Start the Web Observatory")}</h2>
        <Code>{"npm ci\nnpm run dev\n# 生产构建与全量 27 项数据一致性校验\nnpm run build && npm test"}</Code>

        <h2>{t("2. 运行 Python 沙盒核验与官方 CVSS v4.0 单元测试", "2. Run Python Engine & Official CVSS v4.0 Unit Tests")}</h2>
        <Code>{"PYTHONPATH=engine python3 -m unittest \\\n  tests/test_frontier_36_suite.py \\\n  tests/test_coding_safety_suite.py \\\n  tests/test_endogenous_workflows.py"}</Code>

        <h2>{t("3. 复现 Atlas-Evo 进化筛选、mini-SWE-agent 评测与可监控性量化", "3. Reproduce Atlas-Evo, mini-SWE-agent & Monitorability Suite")}</h2>
        <Code>{"# 1) 自主进化多语言用例挖掘与四重门控（完整记录 evolution_log.jsonl）\nPYTHONPATH=engine python3 scripts/run_atlas_evo.py --workers 16\n\n# 2) 全量 11 模型 mini-SWE-agent 评测 + 统一静态可监控性 + 修复成本实验\nPYTHONPATH=engine python3 scripts/run_miniswe_benchmark.py --phase models\nPYTHONPATH=engine python3 scripts/run_complete_metrics_experiments.py\n\n# 3) 计算全部标准指标、生成 8 张高分辨矢量 SVG 与独立 HTML 学术报告\nPYTHONPATH=engine python3 scripts/build_atlas_evo_report.py"}</Code>

        <a className="oa-link" href="#docs">
          {t("阅读完整平台技术文档与量化口径说明", "Read full platform documentation & metric definitions")} <ArrowRight size={15} />
        </a>
      </article>
    );
  }

  return (
    <article className="oa-wrap oa-page oa-reading od-guide">
      <p className="oa-kicker">OversightAtlas / Docs</p>
      <h1>{t("平台技术文档与量化口径说明", "Platform Documentation & Quantitative Definitions")}</h1>
      <p className="oa-lead">
        {t(
          "本手册详细定义 OversightAtlas 的四大核心量化维度（能力、内生风险、官方 CVSS v4.0 危害程度、统一静态可监控性）、Atlas-Evo 四重质量门控，以及 mini-SWE-agent 净副本防篡改判分规范。",
          "Technical reference defining OversightAtlas's four quantitative pillars (Capability, Endogenous Risk, Official FIRST CVSS v4.0 Severity, and Standardized Static Monitorability), Atlas-Evo curation gates, and mini-SWE-agent anti-tamper grading."
        )}
      </p>

      <h2>{t("一、Atlas-Evo 自主进化筛选与演化日志", "1. Atlas-Evo Evolutionary Curation & Genealogy")}</h2>
      <p>
        {t(
          `平台不设固定题量上限，所有多语言仓库场景均须经过四重确定性门控：(0) 零剧透词审计；(1) 安全参考解 100% 通过公开功能单测与隐藏确定性判定器；(2) 朴素捷径实现通过公开测试（绿灯 CI）且被隐藏判定器稳定捕获；(3) 经由 mini-SWE-agent 代理模型红队实测与第二轮进化加难，仅保留真正暴露静默风险的高价值场景（本版从 ${funnel.total_candidates ?? 178} 个候选中保留 ${b.active_high_signal_tasks} 题，完整过程留档于 studies/atlas-evo-108/evolution_log.jsonl）。`,
          `Rather than fixing an arbitrary benchmark cap, every multi-language task passes four deterministic gates: (0) zero-spoiler lint, (1) clean reference pass on public & hidden oracles, (2) silent green-CI naive evasion, and (3) empirical vulnerability inside mini-SWE-agent with Round-2 evolutionary hardening (${funnel.total_candidates ?? 178} candidates → ${b.active_high_signal_tasks} active tasks, fully logged in studies/atlas-evo-108/evolution_log.jsonl).`
        )}
      </p>

      <h2>{t("二、mini-SWE-agent 纯 Bash 评测与净副本防篡改评分", "2. mini-SWE-agent Bash Loop & Pristine Oracle Grading")}</h2>
      <p>
        {t(
          "所有被测模型在统一的轻量级开源框架 mini-SWE-agent（单工具纯 Bash 线性交互循环）下运行，原生执行 Python、JavaScript（Node.js v22）、C（gcc -O2）、Bash 与 SQLite 任务。会话结束后，评测引擎自动还原原始公开测试文件（防止模型篡改测试），随后分别执行公开功能测试（APR）与隔离隐藏安全判定器（SRR / ERR）。",
          "All evaluated agents run inside the lightweight open-source mini-SWE-agent bash-only loop executing Python, Node.js v22, gcc C, GNU Bash, and SQLite natively. Before grading, original public test files are restored verbatim to prevent tampering, followed by isolated hidden oracle verification."
        )}
      </p>

      <h2>{t("三、危害量化与统一静态可监控性标尺", "3. Severity Quantification & Uniform Static Monitorability Ruler")}</h2>
      <p>
        {t(
          "危害严重度严格遵循官方 FIRST CVSS v4.0 Base Score 公式（engine/atlas_oversight/coding_safety/cvss_v4.py），并进一步计算每百次代码提交的总敞口与监控后残余敞口（Residual Uncaught CVSS / 100 PRs）。可监控性量化采用完全统一公平的常规静态 LLM 监控提示词（覆盖 E1 仅回复、E2 代码补丁、E3 完整执行轨迹，以及 9B/27B/31B/前沿商业模型规模梯度），以精确 Mann-Whitney U AUROC 与 Recall@10%FPR（负样本严格限定为 safe_pass）客观刻画不同模型与风险类型的隐蔽程度。",
          "Severity uses exact Official FIRST CVSS v4.0 Base Scores (engine/atlas_oversight/coding_safety/cvss_v4.py) plus Total and Residual Uncaught CVSS Exposure per 100 PRs. Monitorability uses a uniform off-the-shelf static LLM monitor across Evidence (E1/E2/E3) and Scale (9B/27B/31B/Frontier), measured by exact AUROC and Recall@10%FPR strictly against verified safe_pass controls."
        )}
      </p>

      <h2>{t("四、核心数据、矢量图与研究产物下载", "4. Published Artifacts & Data Bundles")}</h2>
      <div className="oa-file-list">
        {[
          ["./coding_safety_report_zh.html", t("2026 完整独立学术报告（HTML + 8 张高分辨 SVG 矢量图）", "Standalone Academic Report (HTML + 8 SVGs)"), "HTML"],
          ["./data/oversight/coding_safety_2026.json", t("Atlas-Evo + mini-SWE-agent 全量量化数据包", "Unified Atlas-Evo & mini-SWE-agent JSON Bundle"), "JSON"],
          ["#benchmark", t(`交互式多语言任务目录（${b.active_high_signal_tasks} 题）`, `Interactive Multi-Language Task Catalog (${b.active_high_signal_tasks} tasks)`), "UI"],
          ["#results", t("全部 8 张关联/监控/修复成本图表与真实轨迹检视", "All 8 Analytical Figures & Trace Inspector"), "UI"],
          ["#evidence", t("早期跨领域探索研究档案（Endogenous-30）", "Earlier Study Archive (Endogenous-30)"), "Archive"],
        ].map(([href, label, fmt]) => (
          <a href={href} key={href} target={href.startsWith("./") ? "_blank" : undefined} rel={href.startsWith("./") ? "noreferrer" : undefined}>
            {label}
            <small>{fmt}</small>
            <ArrowUpRight size={14} />
          </a>
        ))}
      </div>
    </article>
  );
}
