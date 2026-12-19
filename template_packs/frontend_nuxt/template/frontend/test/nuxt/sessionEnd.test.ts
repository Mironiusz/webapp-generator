import { screen } from "@testing-library/vue";
import { afterEach, describe, expect, it } from "vitest";

import { createInactiveUserResponse, createJsonResponse, createNotAuthenticatedResponse, createUser, LOGIN_PATH, ME_PATH } from "../fixtures/apiResponses";
import { createPendingResponse, getCurrentRoute, logIn, renderApp, resetApp, stubApi, stubApiByPath, stubMeResponses, TOKEN_STORAGE_KEY } from "../fixtures/renderApp";

const EMAIL = "jan@example.com";
const PASSWORD = "Haslo-testowe-123";
const OLD_TOKEN = "token-wygasly";
const NEW_TOKEN = "token-nowy";

afterEach(resetApp);

describe("entering a page", () => {
  it("opens the login page without a message and without a request when there is no token", async () => {
    const requests = stubApiByPath(new Map());
    await renderApp("/?tab=profile");

    await expect.poll(() => getCurrentRoute().path).toBe("/login");
    expect(getCurrentRoute().query.redirect).toBe("/?tab=profile");
    expect(screen.queryByRole("alert")).toBeNull();
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
    expect(requests).toEqual([]);
  });

  it.each(["/login", "/register"])("opens the home page instead of %s for a logged in user", async (route) => {
    stubApiByPath(new Map([[ME_PATH, createJsonResponse(200, createUser())]]));
    await renderApp(route, { token: NEW_TOKEN });

    expect(await screen.findByText("Email: jan@example.com")).toBeDefined();
    expect(getCurrentRoute().fullPath).toBe("/");
  });
});

describe("KA-API-04, KA-API-13: session rejected by the backend", () => {
  it.each([
    { name: "an invalid token", response: createNotAuthenticatedResponse(), message: "Sesja wygasła. Zaloguj się ponownie." },
    { name: "an inactive user", response: createInactiveUserResponse(), message: "Konto jest nieaktywne." },
  ])("removes the token after $name and returns to the page after the next login", async ({ response, message }) => {
    const requests = stubMeResponses([response, createJsonResponse(200, createUser())], NEW_TOKEN);
    await renderApp("/?tab=profile", { token: OLD_TOKEN });

    expect((await screen.findByRole("alert")).textContent).toBe(message);
    expect(getCurrentRoute().path).toBe("/login");
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();

    await logIn(EMAIL, PASSWORD);

    expect(await screen.findByText("Email: jan@example.com")).toBeDefined();
    expect(getCurrentRoute().fullPath).toBe("/?tab=profile");
    expect(requests.map(({ path, authorization }) => [path, authorization])).toEqual([
      [ME_PATH, `Bearer ${OLD_TOKEN}`],
      [LOGIN_PATH, null],
      [ME_PATH, `Bearer ${NEW_TOKEN}`],
    ]);
  });

  it("keeps the return address when the second of two rejected requests answers after the redirect", async () => {
    const first = createPendingResponse();
    const second = createPendingResponse();
    const requests = stubApi(() => (requests.length === 1 ? first.response : second.response));
    await renderApp("/?tab=profile", { token: OLD_TOKEN });
    const secondRequest = useNuxtApp()
      .$api(ME_PATH)
      .catch((error: unknown) => error);

    first.send(createNotAuthenticatedResponse());
    await expect.poll(() => getCurrentRoute().path).toBe("/login");
    second.send(createNotAuthenticatedResponse());
    await secondRequest;

    expect(getCurrentRoute().query.redirect).toBe("/?tab=profile");
    expect((await screen.findByRole("alert")).textContent).toBe("Sesja wygasła. Zaloguj się ponownie.");
    expect(requests.map(({ authorization }) => authorization)).toEqual([`Bearer ${OLD_TOKEN}`, `Bearer ${OLD_TOKEN}`]);
  });
});
