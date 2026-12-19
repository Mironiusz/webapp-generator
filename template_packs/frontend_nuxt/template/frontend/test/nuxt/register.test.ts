import { fireEvent, screen } from "@testing-library/vue";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import { createJsonResponse, createUser, createUserExistsResponse, REGISTER_PATH } from "../fixtures/apiResponses";
import { createPendingResponse, getCurrentRoute, getFieldError, renderApp, resetApp, stubApi, stubApiByPath, TOKEN_STORAGE_KEY } from "../fixtures/renderApp";

const EMAIL = "jan@example.com";
const PASSWORD = "Haslo-testowe-123";
const USERNAME_LABEL = "Nazwa użytkownika (opcjonalnie)";

/** Odpowiada na rejestrację tak jak backend, który przyjął dane z podaną nazwą użytkownika albo bez niej. */
function stubSuccessfulRegistration(username: string | null = null) {
  return stubApiByPath(new Map([[REGISTER_PATH, createJsonResponse(201, createUser({ email: EMAIL, username }))]]));
}

/** Wpisuje podane wartości w pola formularza rejestracji. Puste wartości pomija. */
async function fillForm({ email = EMAIL, username = "", password = PASSWORD } = {}) {
  const user = userEvent.setup();
  if (email) await user.type(screen.getByLabelText("Email"), email);
  if (username) await user.type(screen.getByLabelText(USERNAME_LABEL), username);
  if (password) await user.type(screen.getByLabelText("Hasło"), password);

  return user;
}

/** Zwraca przycisk wysyłający formularz rejestracji. */
function getSubmitButton() {
  return screen.getByRole<HTMLButtonElement>("button", { name: "Zarejestruj się" });
}

/** Wysyła formularz zdarzeniem `submit` z pominięciem przycisku, tak jak drugi Enter wciśnięty przed odświeżeniem strony. */
function submitForm() {
  const { form } = getSubmitButton();
  if (!form) throw new Error("Przycisk wysyłania jest poza formularzem");

  return fireEvent.submit(form);
}

afterEach(resetApp);

describe("KA-API-07: successful registration", () => {
  it("opens the login page with a message and the email, without logging in", async () => {
    const requests = stubSuccessfulRegistration("jan");
    await renderApp("/register");

    const user = await fillForm({ username: "jan" });
    await user.click(getSubmitButton());

    expect((await screen.findByRole("alert")).textContent).toBe("Konto zostało utworzone. Zaloguj się.");
    expect(getCurrentRoute().fullPath).toBe("/login");
    expect(screen.getByLabelText<HTMLInputElement>("Email").value).toBe(EMAIL);
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
    expect(requests).toEqual([{ method: "POST", path: REGISTER_PATH, authorization: null, body: JSON.stringify({ email: EMAIL, username: "jan", password: PASSWORD }) }]);
  });

  it("leaves an empty username out of the request", async () => {
    const requests = stubSuccessfulRegistration();
    await renderApp("/register");

    const user = await fillForm();
    await user.click(getSubmitButton());

    await screen.findByRole("alert");
    expect(requests.map(({ body }) => body)).toEqual([JSON.stringify({ email: EMAIL, password: PASSWORD })]);
  });

  it("has a title with the application name", async () => {
    await renderApp("/register");

    await expect.poll(() => document.title).toBe("Rejestracja - Aplikacja");
  });
});

describe("KA-API-09: failed registration", () => {
  it("shows a message for an existing user and keeps the values", async () => {
    stubApiByPath(new Map([[REGISTER_PATH, createUserExistsResponse()]]));
    await renderApp("/register");

    const user = await fillForm({ username: "jan" });
    await user.click(getSubmitButton());

    expect((await screen.findByRole("alert")).textContent).toBe("Konto z takim emailem lub nazwą użytkownika już istnieje.");
    expect(getCurrentRoute().fullPath).toBe("/register");
    expect(screen.getByLabelText<HTMLInputElement>(USERNAME_LABEL).value).toBe("jan");
    expect(getSubmitButton().disabled).toBe(false);
  });
});

describe("KA-API-08: field errors", () => {
  it("shows the first broken rule at each field and sends nothing", async () => {
    const requests = stubSuccessfulRegistration();
    await renderApp("/register");

    const user = await fillForm({ email: "bez-malpy", username: "ab", password: "" });
    await user.click(getSubmitButton());

    expect(getFieldError("Email")).toBe("Podaj poprawny adres email.");
    expect(getFieldError(USERNAME_LABEL)).toBe("Nazwa użytkownika musi mieć od 3 do 64 znaków.");
    expect(getFieldError("Hasło")).toBe("To pole jest wymagane.");
    expect(screen.getByLabelText("Hasło").getAttribute("aria-invalid")).toBe("true");
    expect(requests).toEqual([]);
  });

  it("shows the length rules", async () => {
    stubSuccessfulRegistration();
    await renderApp("/register");

    const user = await fillForm({ email: `${"a".repeat(250)}@example.com`, password: "krotkie" });
    await user.click(getSubmitButton());

    expect(getFieldError("Email")).toBe("Email może mieć najwyżej 254 znaki.");
    expect(getFieldError("Hasło")).toBe("Hasło musi mieć od 8 do 128 znaków.");
  });

  it("removes the errors of the fields the user corrects and keeps the others", async () => {
    stubSuccessfulRegistration();
    await renderApp("/register");

    const user = await fillForm({ email: "", username: "ab", password: "" });
    await user.click(getSubmitButton());
    await user.type(screen.getByLabelText("Email"), "j");
    await user.type(screen.getByLabelText(USERNAME_LABEL), "c");

    expect(getFieldError(USERNAME_LABEL)).toBeUndefined();
    expect(getFieldError("Email")).toBeUndefined();
    expect(screen.getByLabelText("Email").getAttribute("aria-invalid")).toBeNull();
    expect(getFieldError("Hasło")).toBe("To pole jest wymagane.");
  });
});

describe("submitting twice", () => {
  it("sends one request and blocks the button until the response", async () => {
    const { response, send } = createPendingResponse();
    const requests = stubApi(() => response);
    await renderApp("/register");
    await fillForm();

    await submitForm();
    await submitForm();

    expect(requests).toHaveLength(1);
    expect(getSubmitButton().disabled).toBe(true);

    send(createJsonResponse(201, createUser({ email: EMAIL })));

    await expect.poll(() => getCurrentRoute().fullPath).toBe("/login");
  });
});
