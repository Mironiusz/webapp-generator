import { screen } from "@testing-library/vue";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import {
  createInactiveUserResponse,
  createInvalidCredentialsResponse,
  createInvalidRequestResponse,
  createJsonResponse,
  createServerErrorResponse,
  createTokenResponse,
  createUser,
  LOGIN_PATH,
  ME_PATH,
} from "../fixtures/apiResponses";
import { createPendingResponse, followLink, getCurrentRoute, getFieldError, logIn, renderApp, resetApp, stubApi, stubApiByPath, TOKEN_STORAGE_KEY } from "../fixtures/renderApp";

const EMAIL = "jan@example.com";
const PASSWORD = "Haslo-testowe-123";
const TOKEN = "token-testowy";

/** Odpowiada na logowanie tokenem, a na pobranie użytkownika jego danymi. */
function stubSuccessfulLogin() {
  return stubApiByPath(
    new Map([
      [LOGIN_PATH, createTokenResponse(TOKEN)],
      [ME_PATH, createJsonResponse(200, createUser({ email: EMAIL }))],
    ]),
  );
}

afterEach(resetApp);

describe("KA-API-02: successful login", () => {
  it("sends the credentials without a token and opens the page the user came from", async () => {
    const requests = stubSuccessfulLogin();
    await renderApp("/login?redirect=/%3Ftab%3Dprofile%23details");

    await logIn(EMAIL, PASSWORD);

    expect(await screen.findByText(`Email: ${EMAIL}`)).toBeDefined();
    expect(getCurrentRoute().fullPath).toBe("/?tab=profile#details");
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBe(TOKEN);
    expect(requests[0]).toEqual({ method: "POST", path: LOGIN_PATH, authorization: null, body: JSON.stringify({ email: EMAIL, password: PASSWORD }) });
  });

  it("opens the home page instead of a foreign return address", async () => {
    stubSuccessfulLogin();
    await renderApp("/login?redirect=//example.com/notes");

    await logIn(EMAIL, PASSWORD);

    expect(await screen.findByText(`Email: ${EMAIL}`)).toBeDefined();
    expect(getCurrentRoute().fullPath).toBe("/");
  });

  it("has a title with the application name", async () => {
    await renderApp("/login");

    await expect.poll(() => document.title).toBe("Logowanie - Aplikacja");
  });
});

describe("KA-API-03, KA-API-12: failed login", () => {
  it.each([
    { name: "rejected credentials", response: createInvalidCredentialsResponse(), message: "Nieprawidłowy email lub hasło." },
    { name: "an inactive user", response: createInactiveUserResponse(), message: "Konto jest nieaktywne." },
    { name: "data rejected by the server", response: createInvalidRequestResponse(), message: "Serwer odrzucił dane. Sprawdź pola formularza i spróbuj ponownie." },
    { name: "a server error", response: createServerErrorResponse(), message: "Wystąpił błąd serwera. Spróbuj ponownie za chwilę." },
  ])("shows a message after $name and keeps the form ready for another try", async ({ response, message }) => {
    stubApiByPath(new Map([[LOGIN_PATH, response]]));
    await renderApp("/login");

    await logIn(EMAIL, PASSWORD);

    expect((await screen.findByRole("alert")).textContent).toBe(message);
    expect(getCurrentRoute().fullPath).toBe("/login");
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
    expect(screen.getByLabelText<HTMLInputElement>("Email").value).toBe(EMAIL);
    expect(screen.getByRole<HTMLButtonElement>("button", { name: "Zaloguj się" }).disabled).toBe(false);
  });

  it("shows a message when the backend does not respond", async () => {
    stubApi(() => Promise.reject(new TypeError("Failed to fetch")));
    await renderApp("/login");

    await logIn(EMAIL, PASSWORD);

    expect((await screen.findByRole("alert")).textContent).toBe("Brak połączenia z serwerem. Spróbuj ponownie za chwilę.");
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
  });
});

describe("KA-API-03: field errors", () => {
  it("shows the first broken rule at each field, sends nothing and removes the error of a corrected field", async () => {
    const requests = stubSuccessfulLogin();
    await renderApp("/login");
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Email"), "bez-malpy");

    await user.click(screen.getByRole("button", { name: "Zaloguj się" }));

    expect(getFieldError("Email")).toBe("Podaj poprawny adres email.");
    expect(getFieldError("Hasło")).toBe("To pole jest wymagane.");
    expect(requests).toEqual([]);

    await user.type(screen.getByLabelText("Hasło"), "H");

    expect(getFieldError("Hasło")).toBeUndefined();
    expect(getFieldError("Email")).toBe("Podaj poprawny adres email.");
  });
});

describe("message above the form", () => {
  it("shows the notice from the registration until the form is sent", async () => {
    stubApi(() => createPendingResponse().response);
    useSessionStore().finishRegistration(EMAIL);
    await renderApp("/login");

    expect((await screen.findByRole("alert")).textContent).toBe("Konto zostało utworzone. Zaloguj się.");

    await logIn(EMAIL, PASSWORD);

    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("does not show the notice again after a failed login and a visit to the registration", async () => {
    stubApiByPath(new Map([[LOGIN_PATH, createInvalidCredentialsResponse()]]));
    useSessionStore().finishRegistration(EMAIL);
    await renderApp("/login");
    await logIn(EMAIL, PASSWORD);
    await screen.findByText("Nieprawidłowy email lub hasło.");

    await followLink("Zarejestruj się");
    await screen.findByRole("heading", { name: "Rejestracja" });
    await followLink("Zaloguj się");
    await screen.findByRole("heading", { name: "Logowanie" });

    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("hides the previous error and blocks the button while the next attempt is in progress", async () => {
    const retry = createPendingResponse();
    const requests = stubApi(() => (requests.length === 1 ? createInvalidCredentialsResponse() : retry.response));
    await renderApp("/login");
    await logIn(EMAIL, PASSWORD);
    await screen.findByRole("alert");

    await userEvent.setup().click(screen.getByRole("button", { name: "Zaloguj się" }));

    expect(requests).toHaveLength(2);
    expect(screen.getByRole<HTMLButtonElement>("button", { name: "Zaloguj się" }).disabled).toBe(true);
    expect(screen.queryByRole("alert")).toBeNull();
  });
});
