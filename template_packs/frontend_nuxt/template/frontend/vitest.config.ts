import { defineVitestProject } from "@nuxt/test-utils/config";
import { defineConfig } from "vitest/config";

/** Zwraca projekt testów w środowisku `node`, z plikami z katalogu o tej samej nazwie co projekt. */
function defineNodeProject(name: string) {
  return { test: { name, include: [`test/${name}/**/*.test.ts`], environment: "node" } };
}

export default defineConfig({
  test: {
    projects: [
      defineNodeProject("unit"),
      defineNodeProject("integration"),
      defineNodeProject("happy-path"),
      await defineVitestProject({
        test: {
          name: "nuxt",
          include: ["test/nuxt/**/*.test.ts"],
          environment: "nuxt",
          globals: true,
          environmentOptions: {
            nuxt: { overrides: { runtimeConfig: { public: { apiBaseUrl: "http://api.example.com" } } } },
          },
        },
      }),
    ],
  },
});
