/**
 * Wpuszcza na stronę tylko z tokenem, a bez niego otwiera logowanie z adresem powrotu.
 * O dostępie do danych decyduje backend, więc strażnik nie sprawdza, czy token jest ważny.
 */
export default defineNuxtRouteMiddleware((to) => {
  if (!useSessionStore().token) return navigateTo({ path: "/login", query: { redirect: to.fullPath } });
});
