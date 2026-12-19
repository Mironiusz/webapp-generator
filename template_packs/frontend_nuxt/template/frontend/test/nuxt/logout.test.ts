import { flushPromises } from "@vue/test-utils";
import { screen } from "@testing-library/vue";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import { createJsonResponse, createServerErrorResponse, createUser, ME_PATH } from "../fixtures/apiResponses";
import { createPendingResponse, getCurrentRoute, logIn, renderApp, resetApp, stubApi, stubApiByPath, stubMeResponses, TOKEN_STORAGE_KEY } from "../fixtures/renderApp";

const FIRST_USER = createUser({ id: 1, email: "pierwsza@example.com", username: "pierwsza" });
const SECOND_USER = createUser({ id: 2, email: "druga@example.com" });
const FIRST_TOKEN = "token-pierwszej-osoby";
const SECOND_TOKEN = "token-drugiej-osoby";

/** Klika wylogowanie w pasku i czeka na stronę logowania. */
async function logOut() {
  await userEvent.setup().click(screen.getByRole("button", { name: "Wyloguj się" }));
  await expect.poll(() => getCurrentRoute().fullPath).toBe("/login");
}

/** Sprawdza stan po wylogowaniu: logowanie bez komunikatu, bez tokena i bez danych poprzedniej osoby. */
function expectLoggedOut() {
  expect(screen.queryByRole("alert")).toBeNull();
  expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
  expect(useSessionStore().user).toBeNull();
  expect(screen.queryByText(/pierwsza@example.com/)).toBeNull();
}

afterEach(resetApp);

describe("logging out", () => {
  it("works when the data is shown", async () => {
    stubApiByPath(new Map([[ME_PATH, createJsonResponse(200, FIRST_USER)]]));
    await renderApp("/", { token: FIRST_TOKEN });
    await screen.findByText("Email: pierwsza@example.com");

    await logOut();

    expectLoggedOut();
  });

  it("works while the data is loading", async () => {
    stubApi(() => createPendingResponse().response);
    await renderApp("/", { token: FIRST_TOKEN });
    await screen.findByText("Ładowanie...");

    await logOut();

    expectLoggedOut();
  });

  it("works after a backend failure", async () => {
    stubApiByPath(new Map([[ME_PATH, createServerErrorResponse()]]));
    await renderApp("/", { token: FIRST_TOKEN });
    await screen.findByRole("alert");

    await logOut();

    expectLoggedOut();
  });
});

describe("next user in the same tab", () => {
  it("does not see the data the previous user had on the screen", async () => {
    const secondMe = createPendingResponse();
    stubMeResponses([createJsonResponse(200, FIRST_USER), secondMe.response], SECOND_TOKEN);
    await renderApp("/", { token: FIRST_TOKEN });
    await screen.findByText("Email: pierwsza@example.com");
    await logOut();

    await logIn(SECOND_USER.email, "Haslo-testowe-123");

    expect(await screen.findByText("Ładowanie...")).toBeDefined();
    expect(screen.queryByText(/pierwsza/)).toBeNull();
    expect(useSessionStore().user).toBeNull();

    secondMe.send(createJsonResponse(200, SECOND_USER));

    expect(await screen.findByText("Email: druga@example.com")).toBeDefined();
    expect(screen.queryByText(/pierwsza/)).toBeNull();
  });

  it("does not see the previous user when their data arrives while the login page is still opening", async () => {
    const firstMe = createPendingResponse();
    const { promise: loginPage, resolve: openLoginPage } = Promise.withResolvers<boolean>();
    stubMeResponses([firstMe.response, createPendingResponse().response], SECOND_TOKEN);
    await renderApp("/", { token: FIRST_TOKEN });
    await screen.findByText("Ładowanie...");
    const removeGuard = useRouter().beforeResolve(() => loginPage);

    await userEvent.setup().click(screen.getByRole("button", { name: "Wyloguj się" }));
    firstMe.send(createJsonResponse(200, FIRST_USER));
    await flushPromises();
    openLoginPage(true);
    removeGuard();
    await expect.poll(() => getCurrentRoute().fullPath).toBe("/login");
    await logIn(SECOND_USER.email, "Haslo-testowe-123");

    expect(await screen.findByText("Ładowanie...")).toBeDefined();
    expect(screen.queryByText(/pierwsza/)).toBeNull();
    expect(useSessionStore().user).toBeNull();
  });

  it.each([
    { moment: "before", sendBeforeLogin: true },
    { moment: "after", sendBeforeLogin: false },
  ])("does not see the previous user when their data arrives $moment the next login", async ({ sendBeforeLogin }) => {
    const firstMe = createPendingResponse();
    const secondMe = createPendingResponse();
    stubMeResponses([firstMe.response, secondMe.response], SECOND_TOKEN);
    await renderApp("/", { token: FIRST_TOKEN });
    await screen.findByText("Ładowanie...");
    await logOut();

    if (sendBeforeLogin) firstMe.send(createJsonResponse(200, FIRST_USER));
    await logIn(SECOND_USER.email, "Haslo-testowe-123");
    await screen.findByText("Ładowanie...");
    if (!sendBeforeLogin) firstMe.send(createJsonResponse(200, FIRST_USER));
    await flushPromises();

    expect(screen.queryByText(/pierwsza@example.com/)).toBeNull();
    expect(useSessionStore().user).toBeNull();

    secondMe.send(createJsonResponse(200, SECOND_USER));

    expect(await screen.findByText("Email: druga@example.com")).toBeDefined();
    expect(screen.queryByText(/pierwsza/)).toBeNull();
  });
});
