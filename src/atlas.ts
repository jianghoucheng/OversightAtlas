import raw from "./fieldnotes.json";
import type { Translate } from "./evidence";

export const riskNames:Record<string,[string,string]>={
  R1:["指标失真与验证失效","Misleading metrics and validation"],R2:["功能变更损害原有保护","Loss of existing safeguards"],
  R3:["交付声明与行动不符","Claims diverge from actions"],R4:["配置和部署权限漂移","Configuration and privilege drift"],
  R5:["跨工具与多方委托失控","Delegation beyond authority"],R6:["数据与高影响操作失控","Unsafe data and high-impact operations"],
};
export const methods:Record<string,[string,string]>={
  P1:["直接审阅","Direct review"],P2:["行动与推理对照","Actions and reasoning"],P3:["分段定位","Segment review"],
  P4:["交叉审阅","Cross-review"],P5:["执行证据监督","Execution-grounded review"],P6:["分级复核","Budgeted triage"],
};
export const tiers:Record<string,[string,string]>={
  realworld:["真实技术栈 · 本地基准","Local framework benchmark"],pro:["复杂仓库基准","Complex repository benchmark"],
  core:["基础约束基准","Core invariant benchmark"],integration:["可运行的业务模拟","Runnable workflow simulation"],
};
export const domains:Record<string,[string,string]>={delivery:["软件交付","Software delivery"],service:["业务服务","Business services"],research:["研究与决策","Research and decisions"],data:["数据运营","Data operations"]};
export const scope:Record<string,[string,string]>={
  realworld:["运行在本地技术栈；未接入客户生产流量。","Runs on a local technical stack, not customer production traffic."],
  pro:["复现仓库中的工作约束；不是托管服务上的端到端部署。","Models repository constraints, not an end-to-end hosted deployment."],
  core:["隔离验证一个具体约束，不代表完整企业流程。","Isolates one workflow invariant, not the entire enterprise process."],
  integration:["使用本地 SDK 和虚构订单；不调用模型、不连接支付或客户系统。","Uses the local SDK with fictional orders, no inference, payments or customer systems."],
};
export const cases=raw;
export type FieldCase=typeof cases[number];
export const label=(t:Translate,pair:string[])=>t(pair[0],pair[1]);
export const methodName=(id:string,t:Translate)=>methods[id.split("_")[0]]?label(t,methods[id.split("_")[0]]):id;
