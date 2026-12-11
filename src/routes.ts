export const evidencePages = ["evidence", "models", "oversight", "guardrails", "autopsy", "certify"] as const;
export type EvidencePage = typeof evidencePages[number];
export const pageOf = (hash: string) => {
  const page = hash.replace(/^#/, "").split("/")[0];
  return (["coding", "endogenous", "benchmark", "results", "blog", "quickstart", "docs", "scenarios","governance","connect","replay","protocols", "workbench", "resources", ...evidencePages] as string[]).includes(page) ? page : "home";
};
