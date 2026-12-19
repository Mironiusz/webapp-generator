const REQUEST_TIMEOUT_MS = 10_000;

/**
 * Podaje stronom klienta API jako `$api`.
 * Sesję odrzuconą przez backend kończy tylko to miejsce, a po zalogowaniu użytkownik wraca na stronę, z której wypadł.
 */
export default defineNuxtPlugin(() => {
  const session = useSessionStore();
  const router = useRouter();

  const api = createApiClient({
    baseUrl: useRuntimeConfig().public.apiBaseUrl,
    timeoutMs: REQUEST_TIMEOUT_MS,
    getToken: () => session.token,
    onSessionEnd: async (reason) => {
      const redirect = router.currentRoute.value.fullPath;
      session.end(reason);
      await router.push({ path: "/login", query: { redirect } });
    },
  });

  return { provide: { api } };
});
