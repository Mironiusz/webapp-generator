/** Przenosi zalogowanego z logowania i rejestracji na stronę główną. */
export default defineNuxtRouteMiddleware(() => {
  if (useSessionStore().token) return navigateTo("/");
});
