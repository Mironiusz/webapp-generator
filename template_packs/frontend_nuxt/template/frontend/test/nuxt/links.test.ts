import { screen } from "@testing-library/vue";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import { createJsonResponse, createTokenResponse, createUser, LOGIN_PATH, ME_PATH, REGISTER_PATH } from "../fixtures/apiResponses";
import { followLink, getCurrentRoute, logIn, renderApp, resetApp, stubApiByPath } from "../fixtures/renderApp";

const EMAIL = "jan@example.com";
const PASSWORD = "Haslo-testowe-123";

afterEach(resetApp);

describe("links between login and registration", () => {
  it("opens the registration without the return address", async () => {
    await renderApp("/login?redirect=/%3Ftab%3Dprofile");

    await followLink("Zarejestruj się");

    expect(getCurrentRoute().fullPath).toBe("/register");
    expect(await screen.findByRole("heading", { name: "Rejestracja" })).toBeDefined();
  });

  it("opens the login from the registration", async () => {
    await renderApp("/register");

    await followLink("Zaloguj się");

    expect(getCurrentRoute().fullPath).toBe("/login");
    expect(await screen.findByRole("heading", { name: "Logowanie" })).toBeDefined();
  });

  it("ends on the home page after registering and logging in", async () => {
    stubApiByPath(
      new Map([
        [REGISTER_PATH, createJsonResponse(201, createUser())],
        [LOGIN_PATH, createTokenResponse("token-testowy")],
        [ME_PATH, createJsonResponse(200, createUser())],
      ]),
    );
    await renderApp("/login?redirect=/%3Ftab%3Dprofile");
    await followLink("Zarejestruj się");

    const user = userEvent.setup();
    await user.type(await screen.findByLabelText("Email"), EMAIL);
    await user.type(screen.getByLabelText("Hasło"), PASSWORD);
    await user.click(screen.getByRole("button", { name: "Zarejestruj się" }));
    await screen.findByText("Konto zostało utworzone. Zaloguj się.");
    await logIn(EMAIL, PASSWORD);

    expect(await screen.findByText(`Email: ${EMAIL}`)).toBeDefined();
    expect(getCurrentRoute().fullPath).toBe("/");
  });
});
