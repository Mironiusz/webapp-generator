import { screen } from "@testing-library/vue";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import { createJsonResponse, createServerErrorResponse, createUser, ME_PATH } from "../fixtures/apiResponses";
import { createPendingResponse, getCurrentRoute, renderApp, resetApp, stubApi, stubApiByPath, TOKEN_STORAGE_KEY } from "../fixtures/renderApp";

const TOKEN = "token-testowy";

afterEach(resetApp);

describe("KA-API-05: user data", () => {
  it("shows the email and the username, fetched with the token", async () => {
    const requests = stubApiByPath(new Map([[ME_PATH, createJsonResponse(200, createUser({ username: "jan" }))]]));
    await renderApp("/", { token: TOKEN });

    expect(await screen.findByText("Email: jan@example.com")).toBeDefined();
    expect(screen.getByText("Nazwa użytkownika: jan")).toBeDefined();
    expect(requests).toEqual([{ method: "GET", path: ME_PATH, authorization: `Bearer ${TOKEN}`, body: "" }]);
  });

  it("leaves out the username the user did not give", async () => {
    stubApiByPath(new Map([[ME_PATH, createJsonResponse(200, createUser({ username: null }))]]));
    await renderApp("/", { token: TOKEN });

    await screen.findByText("Email: jan@example.com");
    expect(screen.queryByText(/Nazwa użytkownika/)).toBeNull();
  });

  it("has a title with the application name", async () => {
    stubApiByPath(new Map([[ME_PATH, createJsonResponse(200, createUser())]]));
    await renderApp("/", { token: TOKEN });

    await expect.poll(() => document.title).toBe("Twoje konto - Aplikacja");
  });
});

describe("loading", () => {
  it("shows the loading text and the bar until the data arrives", async () => {
    const { response, send } = createPendingResponse();
    stubApi(() => response);
    await renderApp("/", { token: TOKEN });

    expect(await screen.findByText("Ładowanie...")).toBeDefined();
    expect(screen.getByRole("button", { name: "Wyloguj się" })).toBeDefined();
    expect(screen.queryByText(/Email:/)).toBeNull();

    send(createJsonResponse(200, createUser()));

    expect(await screen.findByText("Email: jan@example.com")).toBeDefined();
    expect(screen.queryByText("Ładowanie...")).toBeNull();
  });
});

describe("backend failure", () => {
  it.each([
    { name: "a server error", fail: () => createServerErrorResponse(), message: "Wystąpił błąd serwera. Spróbuj ponownie za chwilę." },
    { name: "a missing response", fail: () => Promise.reject(new TypeError("Failed to fetch")), message: "Brak połączenia z serwerem. Spróbuj ponownie za chwilę." },
  ])("shows a message after $name and loads the data again with the same token", async ({ fail, message }) => {
    const retry = createPendingResponse();
    const requests = stubApi(() => (requests.length === 1 ? fail() : retry.response));
    await renderApp("/", { token: TOKEN });

    expect((await screen.findByRole("alert")).textContent).toBe(message);
    expect(getCurrentRoute().fullPath).toBe("/");
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBe(TOKEN);

    await userEvent.setup().click(screen.getByRole("button", { name: "Spróbuj ponownie" }));

    expect(await screen.findByText("Ładowanie...")).toBeDefined();
    expect(screen.queryByRole("alert")).toBeNull();

    retry.send(createJsonResponse(200, createUser()));

    expect(await screen.findByText("Email: jan@example.com")).toBeDefined();
    expect(requests.map(({ authorization }) => authorization)).toEqual([`Bearer ${TOKEN}`, `Bearer ${TOKEN}`]);
  });
});
