import { defineConfig } from "cf/config";

// A Worker without code: it only serves the files in site/.
export default defineConfig({
  worker: {
    name: "flatpak",
    compatibilityDate: "2026-12-01",
    domains: ["flatpak.iuma.dev"],
    workersDev: false,
    previewUrls: false,
    assets: { notFoundHandling: "none" },
  },
});
