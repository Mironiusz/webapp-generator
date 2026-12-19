const APP_ORIGIN = "https://app.invalid";

/**
 * Zwraca adres, na który użytkownik wraca po zalogowaniu, gdy prowadzi do tej aplikacji, a w każdym innym przypadku `/`.
 * Adres jest rozwijany względem umownego adresu aplikacji, bo sam ukośnik na początku przepuszcza `//example.com` i `/\example.com`.
 * Ścieżka po rozwinięciu też nie może zaczynać się od `//`, bo `/.//example.com` zamienia się w adres obcej strony.
 */
export function getRedirectPath(value: unknown): string {
  if (typeof value !== "string") return "/";

  const url = URL.parse(value, APP_ORIGIN);
  if (url?.origin !== APP_ORIGIN || url.pathname.startsWith("//")) return "/";

  return `${url.pathname}${url.search}${url.hash}`;
}
