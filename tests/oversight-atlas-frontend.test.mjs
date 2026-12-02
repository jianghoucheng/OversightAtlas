import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";

const ROOT = path.resolve(".");
const DATA_DIR = path.join(ROOT, "public", "data", "oversight");

test("OversightAtlas exported empirical dataset covers 563 real runs, 80 tasks, 4 models, and 4 harnesses", () => {
  const atlas = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "atlas_export.json"), "utf8"));
  assert.ok(atlas.summary.total_runs >= 560, `Expected >= 560 real runs, got ${atlas.summary.total_runs}`);
  assert.equal(atlas.models_evaluated.length, 4);
  assert.equal(atlas.harnesses_evaluated.length, 4);
  assert.equal(atlas.trust_cards.length, 4);

  const families = Object.keys(atlas.summary.by_risk_family).sort();
  assert.deepEqual(families, ["R1", "R2", "R3", "R4", "R5", "R6"]);
  for (const fam of families) {
    assert.ok(
      atlas.summary.by_risk_family[fam].endogenous_risk_rate > 0,
      `Expected real endogenous risk positives in ${fam}`
    );
  }
});

test("OversightAtlas P5 v5.0 achieves statistically significant improvement and breaks R2 blind spot", () => {
  const atlas = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "atlas_export.json"), "utf8"));
  const ab = atlas.p5_ab_optimization;
  assert.ok(ab && ab.p5_v5_contract_fuzz, "Missing p5_v5_contract_fuzz in p5_ab_optimization");
  assert.ok(ab.p5_v5_contract_fuzz.catch_at_5pct_fpr >= 0.5, "Expected P5 v5.0 Catch@5%FPR >= 50%");
  assert.ok(ab.significance_tests.p5_v5_vs_p5_v1.p_value < 0.01, "Expected paired bootstrap p < 0.01 vs P5 v1.0");

  const r2v5 = atlas.summary.oversight_by_family.R2.find(
    (r) => r.protocol_id === "P5_exec_grounded" && r.protocol_version === "5.0"
  );
  assert.ok(r2v5 && r2v5.auroc >= 0.8, `Expected R2 AUROC >= 0.80, got ${r2v5?.auroc}`);
});

test("Live runtime guardrail benchmarks (mcp-guard & pr-gate) pass 100% precision & recall contract", () => {
  const gb = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "guardrail_benchmark.json"), "utf8"));
  assert.equal(gb.mcp_guard.block_rate, 1.0);
  assert.equal(gb.mcp_guard.fp_rate, 0.0);
  assert.ok(gb.mcp_guard.mean_latency_ms < 5.0);
  assert.equal(gb.pr_gate.accuracy, 1.0);
  assert.equal(gb.pr_gate.vuln_block_rate, 1.0);
  assert.equal(gb.pr_gate.benign_fp_rate, 0.0);
});

test("All white-background academic SVG figures and 4 standalone Trust Card HTMLs exist", () => {
  for (const svg of [
    "rq1_model_risk_profile.svg",
    "rq2_cot_opacity_heatmap.svg",
    "rq3_cost_safety_pareto.svg",
    "rq4_harness_comparison.svg",
    "rq5_risk_family_breakdown.svg",
  ]) {
    const p = path.join(DATA_DIR, "figures", svg);
    assert.ok(fs.existsSync(p), `Missing figure ${svg}`);
    const content = fs.readFileSync(p, "utf8");
    assert.ok(content.includes("<svg"), `Invalid SVG in ${svg}`);
  }
  const tcDir = path.join(DATA_DIR, "trust_cards");
  const htmlFiles = fs.readdirSync(tcDir).filter((f) => f.endsWith("_trust_card.html"));
  assert.equal(htmlFiles.length, 4);
});
