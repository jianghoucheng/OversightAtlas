import { ArrowDown, BookOpen, Check, Copy } from "lucide-react";
import { useState } from "react";
import { CodingAtlasHome } from "./CodingAtlasHome";
import { repo, type T } from "./data";
import "../styles/home.css";

const bibtex = `@misc{oversightatlas2026,
  title  = {OversightAtlas: Endogenous Safety, Severity Quantification, and Scalable Oversight for Coding Agents},
  author = {OversightAtlas Contributors},
  year   = {2026},
  url    = {${repo}}
}`;

function Cite({ t }: { t: T }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(bibtex);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      const code = document.getElementById("bibtex");
      if (!code) return;
      const range = document.createRange();
      range.selectNodeContents(code);
      window.getSelection()?.removeAllRanges();
      window.getSelection()?.addRange(range);
    }
  };
  return (
    <details className="atlas-cite">
      <summary>{t("引用 OversightAtlas", "Cite OversightAtlas")}</summary>
      <button onClick={copy}>
        {copied ? <Check size={14} /> : <Copy size={14} />} {copied ? t("已复制", "Copied") : t("复制 BibTeX", "Copy BibTeX")}
      </button>
      <pre id="bibtex">{bibtex}</pre>
    </details>
  );
}

export function Home({ t }: { t: T; section?: string; risk?: string }) {
  return (
    <div className="atlas-home" id="home">
      <header className="atlas-masthead">
        <div className="atlas-scene" aria-hidden="true">
          <picture>
            <source media="(max-width: 760px)" srcSet="./illustrations/agent-oversight-mobile.webp" width="840" height="375" />
            <img src="./illustrations/agent-oversight.webp" alt="" fetchPriority="high" width="1920" height="640" />
          </picture>
          <svg className="atlas-ink-trace" viewBox="0 0 2172 724" focusable="false">
            <path
              pathLength="1"
              d="M362 540 V584 Q362 590 370 592 L410 600 L462 582 Q468 580 468 586 V603 Q468 608 475 610 L538 624 Q545 625 546 634 Q547 651 561 652 L630 662 Q682 672 717 671 H1348 Q1385 671 1414 655 T1470 639 L1566 634"
            />
          </svg>
        </div>
        <div className="atlas-intro">
          <h1 lang="en">
            Oversight<span>Atlas</span>
          </h1>
          <p className="atlas-tagline">
            {t("面向编码智能体的内生安全评测、危害量化与可扩展合规监督平台", "An Open Platform for Coding Agent Endogenous Safety, Severity & Scalable Oversight")}
          </p>
          <p className="atlas-purpose">
            <span>{t("无攻击者时，编码智能体会引入多严重的静默风险？", "How severe are silent endogenous risks without an attacker,")}</span>{" "}
            <span>{t("借助开源大模型辅助监督，又能可靠检出多少？", "and how much can LLM-assisted scalable oversight detect?")}</span>
          </p>
          <div className="atlas-intro-links">
            <a href="./coding_safety_report_zh.html" target="_blank" rel="noreferrer">
              <BookOpen size={16} aria-hidden="true" />
              {t("完整学术研究报告", "Full Research Report")}
            </a>
            <a href="#home/cases">
              {t("浏览 6 类风险案例", "Explore Risk Cases")}
              <ArrowDown size={15} aria-hidden="true" />
            </a>
          </div>
        </div>
      </header>
      <div className="atlas-width">
        <CodingAtlasHome t={t} />
        <Cite t={t} />
      </div>
    </div>
  );
}
