import security from "eslint-plugin-security";

import withNuxt from "./.nuxt/eslint.config.mjs";

/**
 * Zwraca konfigurację bez klucza `rules`, żeby skan miał tylko reguły bezpieczeństwa.
 * Pusty obiekt w miejscu klucza zepsułby listę pomijanych plików.
 */
function withoutRules(config) {
  return Object.fromEntries(Object.entries(config).filter(([key]) => key !== "rules"));
}

export default withNuxt().onResolved((configs) => [
  ...configs.map(withoutRules),
  security.configs.recommended,
  { name: "frontend/security", linterOptions: { noInlineConfig: true }, rules: { "vue/no-v-html": "error" } },
]);
