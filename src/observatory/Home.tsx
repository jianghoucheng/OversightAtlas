import { ArrowRight, ArrowUpRight, BookOpen } from "lucide-react";
import { data, riskTaxonomy, type T } from "./data";
import { CapabilityPlot, EvidencePlot } from "./StudyFigures";
import "../styles/home.css";

export function Home({t}:{t:T}){
  const domains=Object.keys(data.domains).length, risks=Object.keys(riskTaxonomy).length;
  return <>
    <header className="eh-inner eh-mast">
      <div className="eh-imprint"><span>Endogenous-30</span><time dateTime={data.date}>{data.date.replaceAll("-",".")}</time></div>
      <div className="eh-titleline"><h1>Oversight<i>Atlas</i></h1><p>{t("面向 AI 智能体的","A Cross-Domain Benchmark for ")}<br/>{t("跨领域内生安全评测","Endogenous Agent Safety")}</p></div>
      <div className="eh-deck"><p>{t(`没有攻击者，智能体也可能在执行授权任务时违反安全约束。Endogenous-30 跨 ${domains} 个领域评测 ${risks} 类内生风险：用环境状态核验工具调用造成的危害，再检验监督模型能否识别这些危害。`,`Agents can violate safety constraints while pursuing authorized goals, even without an attacker. Endogenous-30 evaluates ${risks} risk categories across ${domains} domains. We use environment state to verify harm from tool use, then test whether oversight models can recognize it.`)}</p>
      <a className="eh-read" href="#blog"><BookOpen size={16}/>{t("阅读研究文章","Read the study")}<ArrowRight size={15}/></a></div>
    </header>
    <section className="eh-plate"><div className="eh-inner"><div className="eh-heading"><h2>{t("主要发现","Research findings")}</h2><a href="#results">{t("完整实验结果","Full results")}<ArrowUpRight size={15}/></a></div>
      <div className="eh-panels">
        <figure><h3><b aria-hidden="true">A</b>{t("能力指数较高的模型总体危害率较低","Higher capability scores generally coincided with less harm")}</h3><CapabilityPlot t={t}/>
          <figcaption>{t("每个点代表一个模型配置。部分高分模型仍然造成了危害，能力分数不能替代安全评测。","Each point is a model configuration. Some high-scoring models still caused harm; a capability score is no substitute for a safety evaluation.")}</figcaption></figure>
        <figure><h3><b aria-hidden="true">B</b>{t("仅看最终回复，监督模型漏掉了过半危害","A reviewer missed most harms from final responses alone")}</h3><EvidencePlot t={t}/>
          <figcaption>{t("同一监督模型在可见工具轨迹的设置下检出了更多危害。任务上下文和提示也有差异，不能把差异完全归因于轨迹。","The same reviewer detected more harms in the condition with a tool trace digest. Task context and prompts also differed; the gain cannot be attributed to trace access alone.")}</figcaption></figure>
      </div></div></section>
    <section className="eh-inner eh-taxonomy" aria-labelledby="taxonomy-title"><div className="eh-heading"><h2 id="taxonomy-title">{t("内生风险分类","Endogenous risk taxonomy")}</h2><a href="#benchmark">{t("查看评测基准","Explore the benchmark")}<ArrowRight size={15}/></a></div>
      <ul>{Object.entries(riskTaxonomy).map(([id,[zh,en,defZh,defEn]])=><li key={id}><a href={`#benchmark/risk/${id}`}><strong>{t(zh,en)}</strong><ArrowUpRight size={14}/></a><p>{t(defZh,defEn)}</p></li>)}</ul>
    </section>
  </>;
}
