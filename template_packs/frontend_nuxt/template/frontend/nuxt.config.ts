import tailwindcss from "@tailwindcss/vite";
import { z } from "zod";

export default defineNuxtConfig({
  compatibilityDate: "2026-12-15",
  ssr: false,
  modules: ["@nuxt/eslint", "@pinia/nuxt"],
  css: ["~/assets/css/main.css"],
  app: {
    head: {
      htmlAttrs: { lang: "pl" },
      titleTemplate: "%s %separator %siteName",
      templateParams: { separator: "-", siteName: "Aplikacja" },
    },
  },
  runtimeConfig: {
    public: { apiBaseUrl: z.string() },
  },
  typescript: {
    tsConfig: { include: ["../test/**/*"] },
  },
  eslint: {
    config: { tooling: true },
  },
  vite: {
    plugins: [tailwindcss()],
  },
});
