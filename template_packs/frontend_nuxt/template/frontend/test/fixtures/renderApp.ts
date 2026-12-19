import { renderSuspended } from "@nuxt/test-utils/runtime";
import userEvent from "@testing-library/user-event";
import { screen } from "@testing-library/vue";
import { vi } from "vitest";

import App from "../../app/app.vue";
import { createTokenResponse, LOGIN_PATH } from "./apiResponses";

export const TOKEN_STORAGE_KEY = "access_token";

/** Żądanie wysłane przez aplikację do API, w postaci wygodnej do sprawdzenia w teście. */
export interface ApiRequest {
  method: string;
  path: string;
  authorization: string | null;
  body: string;
}

type ApiHandler = (request: ApiRequest) => Response | Promise<Response>;

/** Podmienia `fetch`, więc zamiast backendu odpowiada podana funkcja. Zwraca listę wysłanych żądań. */
export function stubApi(handler: ApiHandler): ApiRequest[] {
  const requests: ApiRequest[] = [];
  vi.stubGlobal("fetch", async (url: string, init: RequestInit = {}) => {
    const request = {
      method: init.method ?? "GET",
      path: new URL(url).pathname,
      authorization: new Headers(init.headers).get("Authorization"),
      body: typeof init.body === "string" ? init.body : "",
    };
    requests.push(request);

    return handler(request);
  });

  return requests;
}

/**
 * Odpowiada według ścieżki, za każdym razem kopią odpowiedzi, więc ta sama ścieżka może być wołana kilka razy.
 * Żądanie na ścieżkę spoza listy kończy się brakiem odpowiedzi, a test widzi wtedy komunikat o braku połączenia.
 */
export function stubApiByPath(responses: Map<string, Response>): ApiRequest[] {
  return stubApi(async ({ path }) => {
    const response = responses.get(path);
    if (!response) throw new TypeError(`Brak odpowiedzi dla ${path} w teście`);

    return response.clone();
  });
}

/** Odpowiada na kolejne pobrania użytkownika kolejnymi odpowiedziami z listy, a na logowanie podanym tokenem. */
export function stubMeResponses(meResponses: (Response | Promise<Response>)[], token: string): ApiRequest[] {
  return stubApi(({ path }) => {
    if (path === LOGIN_PATH) return createTokenResponse(token);

    return meResponses.shift() ?? Promise.reject(new TypeError("Brak kolejnej odpowiedzi w teście"));
  });
}

/** Odpowiedź, którą test wysyła dopiero wtedy, gdy sam zdecyduje. */
export function createPendingResponse() {
  const { promise, resolve } = Promise.withResolvers<Response>();

  return { response: promise, send: resolve };
}

/**
 * Uruchamia całą aplikację pod podanym adresem, razem ze strażnikami, layoutem i wtyczką API.
 * Token z opcji leży w magazynie i w `sessionStorage`, tak jak po wcześniejszym logowaniu.
 */
export async function renderApp(route: string, { token }: { token?: string } = {}) {
  if (token) useSessionStore().start(token);

  return renderSuspended(App, { route });
}

/** Wpisuje email i hasło na stronie logowania i wysyła formularz. Email wpisany wcześniej, na przykład po rejestracji, zastępuje. */
export async function logIn(email: string, password: string) {
  const user = userEvent.setup();
  await user.clear(screen.getByLabelText("Email"));
  await user.type(screen.getByLabelText("Email"), email);
  await user.type(screen.getByLabelText("Hasło"), password);
  await user.click(screen.getByRole("button", { name: "Zaloguj się" }));
}

/** Zwraca błąd połączony z polem o podanej etykiecie, czyli ten, który czytnik ekranu odczyta przy polu. */
export function getFieldError(label: string) {
  const errorId = screen.getByLabelText(label).getAttribute("aria-describedby");

  return errorId ? document.getElementById(errorId)?.textContent : undefined;
}

/**
 * Przechodzi pod adres linku o podanej nazwie, tak jak przeglądarka po kliknięciu.
 * Kliknięcie w teście nie zmienia strony, bo zaślepka `RouterLink` z `@nuxt/test-utils` anuluje zdarzenie, zanim dostanie je vue-router.
 */
export async function followLink(name: string) {
  const href = screen.getByRole("link", { name }).getAttribute("href");
  if (!href) throw new Error(`Link ${name} nie ma adresu`);

  await useRouter().push(href);
}

/** Zwraca adres strony, którą aplikacja pokazuje, razem z rozłożonymi parametrami. */
export function getCurrentRoute() {
  return useRouter().currentRoute.value;
}

/** Sprząta stan, który aplikacja trzyma poza komponentami: `fetch`, `sessionStorage`, magazyn sesji i dane Nuxta. */
export function resetApp() {
  vi.unstubAllGlobals();
  sessionStorage.clear();
  useSessionStore().$patch({ token: null, user: null, notice: null, registeredEmail: "" });
  clearNuxtData();
}
