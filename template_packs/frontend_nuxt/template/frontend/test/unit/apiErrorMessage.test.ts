import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError, createApiClient } from "../../app/utils/apiClient";
import { getApiErrorMessage } from "../../app/utils/apiErrorMessage";
import {
  createInactiveUserResponse,
  createInvalidCredentialsResponse,
  createInvalidRequestResponse,
  createJsonResponse,
  createNotAuthenticatedResponse,
  createServerErrorResponse,
  createUserExistsResponse,
} from "../fixtures/apiResponses";

const SERVER_ERROR_MESSAGE = "Wystąpił błąd serwera. Spróbuj ponownie za chwilę.";

/** Wysyła żądanie przez klienta API, który zamiast sieci dostaje podany wynik, i zwraca rzucony błąd. */
async function getClientError(result: Response | Error) {
  vi.stubGlobal("fetch", async () => {
    if (result instanceof Error) throw result;

    return result;
  });
  const api = createApiClient({ baseUrl: "http://api.example.com", timeoutMs: 5000, getToken: () => null, onSessionEnd: vi.fn() });

  return api("/api/v1/auth/login", { method: "POST" }).catch((error: unknown) => error);
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("message for a failed request", () => {
  it.each([
    { name: "rejected credentials", response: createInvalidCredentialsResponse(), message: "Nieprawidłowy email lub hasło." },
    { name: "an inactive user", response: createInactiveUserResponse(), message: "Konto jest nieaktywne." },
    { name: "an existing user", response: createUserExistsResponse(), message: "Konto z takim emailem lub nazwą użytkownika już istnieje." },
    { name: "invalid request data", response: createInvalidRequestResponse(), message: "Serwer odrzucił dane. Sprawdź pola formularza i spróbuj ponownie." },
    { name: "a missing session", response: createNotAuthenticatedResponse(), message: SERVER_ERROR_MESSAGE },
    { name: "a server error", response: createServerErrorResponse(), message: SERVER_ERROR_MESSAGE },
    { name: "an unknown detail", response: createJsonResponse(403, { detail: "Not enough permissions" }), message: SERVER_ERROR_MESSAGE },
    { name: "an empty detail", response: createJsonResponse(400, { detail: "" }), message: SERVER_ERROR_MESSAGE },
    { name: "a response without detail", response: createJsonResponse(404, {}), message: SERVER_ERROR_MESSAGE },
  ])("describes $name", async ({ response, message }) => {
    expect(getApiErrorMessage(await getClientError(response))).toBe(message);
  });

  it("describes a missing response", async () => {
    const error = await getClientError(new TypeError("fetch failed"));

    expect(getApiErrorMessage(error)).toBe("Brak połączenia z serwerem. Spróbuj ponownie za chwilę.");
  });

  it("finds the client error wrapped in the cause of another error", async () => {
    const error = await getClientError(createInvalidCredentialsResponse());

    expect(getApiErrorMessage(new Error("Opakowanie", { cause: error }))).toBe("Nieprawidłowy email lub hasło.");
  });
});

describe("message for an error outside the API client", () => {
  it.each([
    { name: "an error in the code", error: new TypeError("Cannot read properties of undefined") },
    { name: "a thrown value that is not an error", error: "tekst" },
    { name: "an error with an unrelated cause", error: new Error("Opakowanie", { cause: new Error("Przyczyna") }) },
  ])("describes $name without its content", ({ error }) => {
    expect(getApiErrorMessage(error)).toBe("Wystąpił nieprzewidziany błąd. Odśwież stronę.");
  });

  it("treats only the API client error as a failed request", () => {
    const error = new ApiError({ kind: "no-response", source: new TypeError("fetch failed") });

    expect(getApiErrorMessage(error)).toBe("Brak połączenia z serwerem. Spróbuj ponownie za chwilę.");
  });
});
