import { renderSuspended } from "@nuxt/test-utils/runtime";
import { screen } from "@testing-library/vue";
import { describe, expect, it } from "vitest";

import ErrorPage from "../../app/error.vue";

describe("error page", () => {
  it("shows a missing page with a link to the home page and its own title", async () => {
    await renderSuspended(ErrorPage, { props: { error: createError({ status: 404, statusText: "Page not found: /nie-ma" }) } });

    expect(screen.getByRole("heading", { name: "Nie ma takiej strony." })).toBeDefined();
    expect(screen.getByRole("link", { name: "Wróć na stronę główną" }).getAttribute("href")).toBe("/");
    await expect.poll(() => document.title).toBe("Nie ma takiej strony - Aplikacja");
  });

  it("shows an unexpected error without its content and without a page title", async () => {
    await renderSuspended(ErrorPage, { props: { error: createError({ status: 500, message: "Treść wyjątku z kodu" }) } });

    expect(screen.getByRole("alert").textContent).toBe("Wystąpił nieprzewidziany błąd. Odśwież stronę.");
    expect(document.body.textContent).not.toContain("Treść wyjątku");
    expect(screen.queryByRole("link")).toBeNull();
    await expect.poll(() => document.title).toBe("Aplikacja");
  });
});
