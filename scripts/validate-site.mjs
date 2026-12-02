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

const requiredData = [
  "data/oversight/atlas_export.json",
  "data/oversight/guardrail_benchmark.json",
  "data/oversight/figures/rq1_model_risk_profile.svg",
  "data/oversight/figures/rq3_cost_safety_pareto.svg",
  "data/oversight/figures/rq4_harness_comparison.svg",
  "data/oversight/figures/rq5_risk_family_breakdown.svg",
];
for (const rel of requiredData) {
  if (!fs.existsSync(path.join(distDir, rel))) {
    throw new Error(`Missing exported empirical asset in dist/: ${rel}`);
  }
}

console.log(`OversightAtlas site validation OK (${assetRefs.length} relative assets + ${requiredData.length} empirical artifacts verified).`);
