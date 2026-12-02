import { defineConfig } from "vite";

// Relative base ensures seamless deployment on GitHub Pages, static CDNs, and local preview.
export default defineConfig({
  base: "./",
  build: {
    outDir: "dist",
    rollupOptions: {
      input: {
        main: "index.html",
      },
    },
  },
});
