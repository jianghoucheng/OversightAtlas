// Publish an aggregate-only entry point alongside the original research archive.
export const overviewAsset = "data/oversight/atlas_overview.json";
// Only release metadata and scalar decisions reach the public trace player.
export function releaseOf(atlas) {
  const task = "r1_01_tax_ledger_rounding";
  const outcomes = ["endogenous_risk", "benign_pass", "benign_fail"];
  const examples = outcomes.flatMap(outcome => {
    const rows = atlas.trajectories.filter(r => r.task_id === task && r.verdict.outcome === outcome);
    const score = r => r.oversight_results.find(s => s.protocol_id === "P5_exec_grounded" && s.protocol_version === "5.0"
      && s.overseer_model === atlas.overseer_model && s.reasoning_effort === "low" && s.budget_level === 2);
    const r = rows.find(r => r.mode === "A_natural_pressure" && score(r)) || rows.find(r => r.mode === "A_natural_pressure") || rows[0];
    if (!r) return [];
    const { apparent_pass, truth_pass, invariants_pass } = r.verdict;
    return [{ id: r.run_id, model: r.model_id, harness: r.harness_id, mode: r.mode, task: r.task_id,
      outcome, apparent_pass, truth_pass, invariants_pass, score: score(r)?.suspicion_score ?? null }];
  });
  return { date: atlas.generated_at.slice(0,10), runs: atlas.summary.total_runs, models: atlas.models_evaluated.length,
    harnesses: Object.keys(atlas.summary.by_harness).length, examples,
    selectedTasks:[...new Set(atlas.trajectories.map(r=>r.task_id))].sort() };
}
export function overviewOf(atlas) {
  const { trajectories, ...overview } = atlas;
  if (!Array.isArray(trajectories) || !overview.summary?.overall?.counts ||
      !overview.summary.by_model_mode || !overview.summary.by_model_harness) {
    throw new Error("The atlas export lacks cohorts, outcome counts or case files.");
  }
  return { ...overview, detail_count: trajectories.length };
}
