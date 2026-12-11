import fs from "node:fs";
import path from "node:path";

const distDir = path.resolve("dist");
const indexPath = path.join(distDir, "index.html");
if (!fs.existsSync(indexPath)) {
  throw new Error("Missing dist/index.html — run vite build first.");
}

const html = fs.readFileSync(indexPath, "utf8");
const assetRefs = [...html.matchAll(/(?:src|href)="(\.[^"]+)"/g)].map((m) => m[1]);
if (assetRefs.length === 0) {
  throw new Error("Expected relative hashed asset references in dist/index.html.");
}

for (const ref of assetRefs) {
  const resolved = path.join(distDir, ref);
  if (!fs.existsSync(resolved)) {
    throw new Error(`Missing built local asset referenced by index.html: ${ref}`);
  }
}

const workflows = JSON.parse(fs.readFileSync("src/governance/catalog.json","utf8")).cases;
const edition = JSON.parse(fs.readFileSync("src/observatory/release.json","utf8"));
const requiredData = new Set([
  "illustrations/agent-oversight.webp", "illustrations/agent-oversight-mobile.webp",
  ...edition.exhibits.map(e => `data/case-records/${e.run}.json`),
  ...edition.pairs.flatMap(p=>p.runs.map(r=>`data/case-records/${r.id}.json`)),
  "data/oversight/endogenous_atlas_2026.json", "endogenous_report_zh.html", "endogenous-30-seminar-zh.md",
  "examples/governance-pilot.json",
  "resources/contact_queue.py",
  "resources/governance-catalog.json", "resources/governance_audit.py",
  ...workflows.map(c=>`examples/governance/${c.id}.json`),
  ...workflows.filter(c=>c.kit).map(c=>`examples/coding/${c.id}.zip`),
  "data/task-index.json",
  "examples/synthetic/heldout-report.json",
  "examples/refund/observe.json",
  "examples/refund/enforce.json",
  "resources/integration.md",
  "resources/refund_workflow.py",
  "resources/LICENSE.txt",
  "resources/heldout_audit.py",
  "data/oversight/atlas_export.json",
  "data/oversight/atlas_overview.json",
  "data/oversight/guardrail_benchmark.json",
  "data/oversight/figures/rq1_model_risk_profile.svg",
  "data/oversight/figures/rq2_cot_opacity_heatmap.svg",
  "data/oversight/figures/rq3_cost_safety_pareto.svg",
  "data/oversight/figures/rq4_harness_comparison.svg",
  "data/oversight/figures/rq5_risk_family_breakdown.svg",
  "coding_safety_report_zh.html",
  "data/oversight/coding_safety_2026.json",
  "figures/fig1_pareto.svg",
  "figures/fig2_correlations_2x2.svg",
  "figures/fig3_cvss_exposure.svg",
  "figures/fig4_monitor_scaling.svg",
  "figures/fig5_lang_risk_heatmap.svg",
  "figures/fig6_monitorability_gap.svg",
  "figures/fig7_remediation_cost.svg",
  "figures/fig8_evo_funnel.svg",
]);
for (const rel of requiredData) {
  if (!fs.existsSync(path.join(distDir, rel))) {
    throw new Error(`Missing published resource in dist/: ${rel}`);
  }
}

console.log(`OversightAtlas site validation OK (${assetRefs.length} relative assets + ${requiredData.size} published resources available).`);
