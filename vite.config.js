import { defineConfig } from "vite";
import { readFileSync } from "node:fs";
import { overviewAsset, overviewOf, releaseOf } from "./scripts/observatory-index.mjs";

const archive = new URL("./public/data/oversight/atlas_export.json", import.meta.url);
const overview = () => JSON.stringify(overviewOf(JSON.parse(readFileSync(archive, "utf8"))));
const downloads = {
  "resources/heldout_audit.py": "scripts/heldout_audit.py",
  "resources/server-acceptance.md": "docs/SERVER_ACCEPTANCE.md",
  "resources/research-position.md": "docs/COMPARISON_LANDSCAPE.md",
  "resources/LICENSE.txt": "LICENSE",
  "resources/refund_workflow.py": "product/examples/refund_workflow.py",
  "resources/integration.md": "product/INTEGRATION.md",
  "resources/governance-guide.md": "docs/OPERATIONAL_OVERSIGHT.md",
  "resources/governance-catalog.json": "src/governance/catalog.json",
  "resources/governance_audit.py": "scripts/governance_audit.py",
  "resources/contact_queue.py": "product/examples/contact_queue.py",
};
const repository = [process.env.VITE_REPOSITORY_URL,
  process.env.GITHUB_REPOSITORY && `https://github.com/${process.env.GITHUB_REPOSITORY}`]
  .find(url => typeof url === "string" && /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/?$/.test(url)) ?? null;
const read = file => readFileSync(new URL(file, import.meta.url));

// Relative base ensures seamless deployment on GitHub Pages, static CDNs, and local preview.
export default defineConfig({
  base: "./",
  define: { __OA_REPOSITORY__: JSON.stringify(repository) },
  plugins: [{
    name: "aggregate-snapshot",
    resolveId(id) { if (id === "virtual:atlas-release") return "\0atlas-release"; },
    load(id) {
      if (id !== "\0atlas-release") return;
      return `export default ${JSON.stringify(releaseOf(JSON.parse(readFileSync(archive, "utf8"))))}`;
    },
    configureServer(server) {
      // In dev invalidate the small virtual module, without importing the raw public archive into the client.
      server.watcher.on("change", path => {
        if (path.endsWith("/public/data/oversight/atlas_export.json")) {
          const mod=server.moduleGraph.getModuleById("\0atlas-release");
          if (mod) server.moduleGraph.invalidateModule(mod);
          server.ws.send({type:"full-reload"});
        }
      });
      for (const [url, file] of Object.entries(downloads)) {
        server.middlewares.use(`/${url}`, (_req, res, next) => {
          try { res.setHeader("Content-Type", "text/plain; charset=utf-8"); res.end(read(file)); } catch (e) { next(e); }
        });
      }
      server.middlewares.use(`/${overviewAsset}`, (_req, res, next) => {
        try {
          res.setHeader("Content-Type", "application/json; charset=utf-8");
          res.end(overview());
        } catch (error) { next(error); }
      });
    },
    generateBundle() {
      this.emitFile({ type: "asset", fileName: overviewAsset, source: overview() });
      for (const [fileName,file] of Object.entries(downloads)) this.emitFile({ type: "asset", fileName, source: read(file) });
    },
  }],
  build: {
    outDir: "dist",
    rollupOptions: {
      input: {
        main: "index.html",
      },
    },
  },
});
