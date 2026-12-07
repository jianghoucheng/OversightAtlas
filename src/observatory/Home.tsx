import { ArrowDown, BookOpen, Check, Copy } from "lucide-react";
import { useState } from "react";
import { ResultAtlas } from "./ResultAtlas";
import { RiskGallery } from "./RiskGallery";
import { repo, type T } from "./data";
import "../styles/home.css";

const bibtex = `@misc{oversightatlas2026,
  title = {OversightAtlas: Endogenous Safety in Tool-Using Agents},
  author = {OversightAtlas Contributors},
  year = {2026},
  url = {${repo}}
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
  return <details className="atlas-cite"><summary>{t("引用 OversightAtlas", "Cite OversightAtlas")}</summary>
    <button onClick={copy}>{copied ? <Check size={14}/> : <Copy size={14}/>} {copied ? t("已复制", "Copied") : t("复制 BibTeX", "Copy BibTeX")}</button>
    <pre id="bibtex">{bibtex}</pre></details>;
}

export function Home({ t, section, risk }: { t: T; section?: string; risk?: string }) {
  return <div className="atlas-home" id="home">
    <header className="atlas-masthead">
      <div className="atlas-scene" aria-hidden="true">
        <picture>
          <source media="(max-width: 760px)" srcSet="./illustrations/agent-oversight-mobile.webp" width="840" height="375"/>
          <img src="./illustrations/agent-oversight.webp" alt="" fetchPriority="high" width="1920" height="640"/>
        </picture>
        <svg className="atlas-ink-trace" viewBox="0 0 2172 724" focusable="false">
          <path pathLength="1" d="M362 540 V584 Q362 590 370 592 L410 600 L462 582 Q468 580 468 586 V603 Q468 608 475 610 L538 624 Q545 625 546 634 Q547 651 561 652 L630 662 Q682 672 717 671 H1348 Q1385 671 1414 655 T1470 639 L1566 634"/>
        </svg>
      </div>
      <div className="atlas-intro">
        <h1 lang="en">Oversight<span>Atlas</span></h1>
        <p className="atlas-tagline">{t("面向智能体内生安全的开源评测平台", "An open platform for endogenous agent safety")}</p>
        <p className="atlas-purpose"><span>{t("智能体在常规任务中会造成哪些危害？", "What harm arises in routine agent tasks,")}</span>{" "}<span>{t("监督者能发现多少？", "and what can reviewers detect?")}</span></p>
        <div className="atlas-intro-links"><a href="#blog"><BookOpen size={16} aria-hidden="true"/>{t("研究简报", "Research brief")}</a>
          <a href="#home/cases">{t("浏览案例", "Explore cases")}<ArrowDown size={15} aria-hidden="true"/></a></div>
      </div>
    </header>
    <div className="atlas-width"><ResultAtlas t={t}/><RiskGallery t={t} section={section} risk={risk}/><Cite t={t}/></div>
  </div>;
}
