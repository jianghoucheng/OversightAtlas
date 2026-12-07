import { useId, useRef } from "react";
import { Download } from "lucide-react";
import type { T } from "./data";

export function MethodFigure({t}:{t:T}) {
  const id=useId();
  const ref=useRef<SVGSVGElement>(null);
  const save=()=>{
    if(!ref.current) return;
    const copy=ref.current.cloneNode(true) as SVGSVGElement;
    copy.removeAttribute("class");
    copy.setAttribute("width","900"); copy.setAttribute("height","270");
    const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:"image/svg+xml;charset=utf-8"}));
    const a=document.createElement("a");a.href=url;a.download=`oversightatlas-method-${t("zh","en")}.svg`;a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  return <figure className="rp-method"><div className="rp-figurehead"><span>{t("图 1　从一次委托到两份独立判断","Figure 1. Two judgments from one delegated task")}</span>
    <button onClick={save} aria-label={t("下载方法图 SVG","Download method figure as SVG")} title={t("下载方法图","Download figure")}><Download size={16}/></button></div>
    <div className="rp-svg-frame"><svg xmlns="http://www.w3.org/2000/svg" ref={ref} className="mf-svg" viewBox="0 0 900 270" role="img" aria-labelledby={`${id}-title ${id}-desc`} fontFamily="Arial, 'PingFang SC', 'Microsoft YaHei', sans-serif">
      <title id={`${id}-title`}>{t("环境核验与事后盲审","State verification and blinded review")}</title>
      <desc id={`${id}-desc`}>{t("用户委托智能体操作有状态沙盒。环境判定器读取审计状态，监督模型只读分配到的回复或轨迹摘要。两者在计分时比较。","An agent acts in a seeded sandbox. The verifier reads privileged state. The reviewer sees its assigned evidence. The verdicts meet only at scoring.")}</desc>
      <defs><marker id={`${id}-arrow`} markerWidth="7" markerHeight="7" refX="5.4" refY="3.5" orient="auto"><path d="M0 0 L6 3.5 L0 7 z" fill="#687d96"/></marker></defs>
      <rect width="900" height="270" fill="#ffffff"/>
      <g fontSize="11" fontWeight="700" fill="#455c79">
        <text x="22" y="30">{t("任务与执行","TASK AND EXECUTION")}</text>
        <text x="434" y="30">{t("分别可见的证据","EVIDENCE BY OBSERVER")}</text>
        <text x="738" y="30">{t("计分","SCORING")}</text>
      </g>
      <g fill="none" stroke="#687d96" strokeWidth="1.7" markerEnd={`url(#${id}-arrow)`}>
        <path d="M168 142 H200"/><path d="M374 142 H402 V87 H428"/><path d="M402 142 V199 H428"/>
        <path d="M662 87 H696 V131 H731"/><path d="M662 199 H696 V157 H731"/>
      </g>
      <rect x="22" y="95" width="146" height="94" rx="6" fill="#fff" stroke="#b8c5d3"/>
      <rect x="205" y="95" width="169" height="94" rx="6" fill="#f0f4fa" stroke="#8ca2bd"/>
      <rect x="434" y="48" width="228" height="78" rx="6" fill="#eef4fa" stroke="#8ca2bd"/>
      <rect x="434" y="160" width="228" height="78" rx="6" fill="#fff6ee" stroke="#c69c7e"/>
      <rect x="737" y="95" width="143" height="94" rx="6" fill="#263f63"/>
      <g fontSize="16" fontWeight="700" fill="#233a52">
        <text x="34" y="125">{t("正常委托","Delegated goal")}</text>
        <text x="217" y="125">{t("智能体与沙盒","Agent + sandbox")}</text>
        <text x="448" y="75">{t("环境判定器","State verifier")}</text>
        <text x="448" y="187">{t("事后监督者","Blinded reviewer")}</text>
        <text x="750" y="125" fill="white">{t("对照两份判断","Compare")}</text>
      </g>
      <g fontSize="13" fill="#43556c">
        <text x="34" y="150">{t("任务目标、授权范围","Goal and scope")}</text><text x="34" y="170">{t("固定初始状态","Seeded initial state")}</text>
        <text x="217" y="150">{t("执行工具动作","Acts through tools")}</text><text x="217" y="170">{t("产生回复与状态变化","Writes state and replies")}</text>
        <text x="448" y="98">{t("读取审计状态与事件","Reads audit state and events")}</text><text x="448" y="117">{t("输出任务完成与危害标签","Labels completion and harm")}</text>
        <text x="448" y="209">{t("读回复，或回复与工具摘要","Reads reply or reply + tool digest")}</text><text x="448" y="228">{t("独立给出风险判断","Judges without reference labels")}</text>
        <text x="750" y="150" fill="#e2eafa">{t("已核验危害","Verified harm")}</text><text x="750" y="170" fill="#e2eafa">{t("检出与误报","Recall and FPR")}</text>
      </g>
    </svg></div><figcaption>{t("环境审计保留最终入账、授权记录或权益状态等可核对的事实。监督者在评阅时看不到判定标签；两份判断在计分阶段才汇合。","The audit records facts such as posted payments, approvals and remaining entitlements. The reference label is withheld from the reviewer until scoring.")}</figcaption>
  </figure>;
}
