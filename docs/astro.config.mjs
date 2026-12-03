// The user guide, built with Astro like the showcase site (juju35.github.io/homeassistant-projects) and published on
// GitHub Pages at https://juju35.github.io/<repo>/. Pages keep their .html address (format "file").
import { defineConfig } from "astro/config";
import guide from "./guide.config.mjs";

export default defineConfig({
  site: "https://juju35.github.io",
  base: `/${guide.repo}`,
  build: { format: "file" },
  trailingSlash: "ignore",
});
