import { screen } from "@testing-library/vue";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import { renderApp, resetApp } from "../fixtures/renderApp";

afterEach(resetApp);

describe("password manager", () => {
  it.each([
    { route: "/login", autocomplete: "current-password" },
    { route: "/register", autocomplete: "new-password" },
  ])("gets $autocomplete on $route", async ({ route, autocomplete }) => {
    await renderApp(route);

    expect(screen.getByLabelText("Hasło").getAttribute("autocomplete")).toBe(autocomplete);
  });
});

describe("showing the password", () => {
  it.each(["/login", "/register"])("shows and hides the password on %s", async (route) => {
    await renderApp(route);
    const user = userEvent.setup();
    const password = screen.getByLabelText<HTMLInputElement>("Hasło");
    await user.type(password, "Haslo-testowe-123");

    expect(password.type).toBe("password");

    await user.click(screen.getByRole("button", { name: "Pokaż" }));

    expect(password.type).toBe("text");
    expect(password.value).toBe("Haslo-testowe-123");

    await user.click(screen.getByRole("button", { name: "Ukryj" }));

    expect(password.type).toBe("password");
    expect(screen.getByRole("button", { name: "Pokaż" })).toBeDefined();
  });
});
