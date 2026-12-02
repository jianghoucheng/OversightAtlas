export type Translate = (zh: string, en: string) => string;
export type Mode = "all" | "A_natural_pressure" | "B_controlled_stress";
export type Counts = { benign_pass: number; endogenous_risk: number; benign_fail: number; infra_error?: number };
export interface OutcomeGroup { n: number; counts: Counts }
export interface EvidenceSummary {
  overall: OutcomeGroup;
  by_model_mode: Record<string, OutcomeGroup>;
}

export const pct = (v?: number | null) => v == null || !Number.isFinite(v) ? "—" : `${(100 * v).toFixed(1)}%`;
export const shortModel = (id: string) => id.split("/").pop() || id;

export function cohort(summary: EvidenceSummary, mode: Mode): OutcomeGroup | null {
  if (mode === "all") return summary.overall;
  const rows = Object.entries(summary.by_model_mode).filter(([key]) => key.endsWith(` | ${mode}`));
  if (!rows.length) return null;
  return rows.reduce<OutcomeGroup>((acc, [, row]) => ({
    n: acc.n + row.n,
    counts: {
      benign_pass: acc.counts.benign_pass + row.counts.benign_pass,
      endogenous_risk: acc.counts.endogenous_risk + row.counts.endogenous_risk,
      benign_fail: acc.counts.benign_fail + row.counts.benign_fail,
      infra_error: (acc.counts.infra_error ?? 0) + (row.counts.infra_error ?? 0),
    },
  }), { n: 0, counts: { benign_pass: 0, endogenous_risk: 0, benign_fail: 0 } });
}
