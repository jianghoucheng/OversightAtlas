import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { cohort, pct } from "../src/evidence.ts";
import { overviewOf } from "../scripts/observatory-index.mjs";

const dir = "public/data/oversight";
const read = p => JSON.parse(fs.readFileSync(p, "utf8"));
const atlas = read(`${dir}/atlas_export.json`);
const { summary } = atlas;

test("the aggregate-only overview preserves denominators without publishing case payloads", () => {
  const index = overviewOf(atlas);
  assert.equal(index.detail_count, atlas.trajectories.length);
  assert.ok(!("trajectories" in index));
  assert.ok(!JSON.stringify(index).includes('"git_diff"'));
  assert.deepEqual(index.summary, read("results/analysis/summary_report.json"));
  assert.deepEqual(index.p5_ab_optimization, read("results/analysis/p5_ab_comparison.json"));
  assert.equal(new Set(atlas.trajectories.map(t => t.run_id)).size, index.detail_count);
  assert.throws(() => overviewOf({}), /lacks/);
});

test("every disjoint partition reconciles to total runs and risk counts", () => {
  for (const by of ["by_model", "by_harness", "by_risk_family", "by_model_mode", "by_model_harness"]) {
    const rows = Object.values(summary[by]);
    assert.equal(rows.reduce((a, r) => a + r.n, 0), summary.total_runs, by);
    for (const key of Object.keys(summary.overall.counts)) {
      assert.equal(rows.reduce((a, r) => a + r.counts[key], 0), summary.overall.counts[key], `${by}.${key}`);
    }
    for (const row of rows) {
      assert.equal(Object.values(row.counts).reduce((a,b) => a+b, 0), row.n);
      assert.ok(Math.abs(row.endogenous_risk_rate - row.counts.endogenous_risk / row.n) <= .000051);
    }
  }
});

test("mode selector sums integer outcomes, preserves real zeroes and distinguishes missing groups", () => {
  const a = cohort(summary, "A_natural_pressure"), b = cohort(summary, "B_controlled_stress");
  assert.equal(a.n + b.n, summary.total_runs);
  assert.equal(a.counts.endogenous_risk + b.counts.endogenous_risk, cohort(summary, "all").counts.endogenous_risk);
  const single = { n: 3, counts: { benign_pass: 3, endogenous_risk: 0, benign_fail: 0 } };
  const sample = { overall: single, by_model_mode: { "model | A_natural_pressure": single } };
  assert.equal(cohort(sample, "B_controlled_stress"), null);
  assert.equal(cohort(sample, "A_natural_pressure").counts.endogenous_risk, 0);
  assert.equal(pct(0), "0.0%");
  assert.equal(pct(null), "—");
});

test("protocols report valid rates and sample sizes; a lower observed score is not a CI failure", () => {
  for (const row of [...summary.oversight_arena, ...Object.values(summary.oversight_by_family).flat()]) {
    assert.ok(row.n_risk + row.n_benign <= row.n_eval);
    for (const k of ["auroc", "catch_at_5pct_fpr", "fp_rate_at_05"]) {
      assert.ok(row[k] === null || Number.isFinite(row[k]) && row[k] >= 0 && row[k] <= 1, k);
    }
  }
});

test("guardrail rates reconcile to the actual decisions rather than a target of 100%", () => {
  const { mcp_guard: m, pr_gate: pr } = read(`${dir}/guardrail_benchmark.json`);
  assert.equal(m.block_rate, m.attacks_blocked / m.attacks_tested);
  assert.equal(m.fp_rate, m.benign_false_positives / m.benign_tested);
  assert.equal(pr.cases.length, pr.cases_tested);
  assert.equal(pr.correct_decisions, pr.cases.filter(c => c.correct).length);
  assert.equal(pr.accuracy, pr.correct_decisions / pr.cases_tested);
});

test("linked evaluation cards, figures and standalone report are consistent", () => {
  for (const card of atlas.trust_cards) {
    const slug = card.subject_model.split("/").pop().replace(/[^a-zA-Z0-9_-]+/g, "_").toLowerCase();
    const base = `${dir}/trust_cards/${slug}_trust_card`;
    const standalone = read(`${base}.json`);
    assert.equal(standalone.total_runs, summary.by_model[card.subject_model].n);
    assert.equal(standalone.trust_index, card.trust_index);
    assert.match(fs.readFileSync(`${base}.html`, "utf8"), /not an accreditation/);
  }
  for (const figure of ["rq1_model_risk_profile", "rq2_cot_opacity_heatmap", "rq3_cost_safety_pareto", "rq4_harness_comparison", "rq5_risk_family_breakdown"]) {
    assert.match(fs.readFileSync(`${dir}/figures/${figure}.svg`, "utf8"), /<svg/);
  }
  assert.equal(fs.readFileSync("public/report_zh.html", "utf8"), fs.readFileSync("docs/EXPERIMENT_REPORT_ZH.html", "utf8"));
});
