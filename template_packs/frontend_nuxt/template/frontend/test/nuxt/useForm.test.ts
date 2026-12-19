import { describe, expect, it } from "vitest";

import { loginSchema } from "../../app/schemas/auth";

const VALUES = { email: "jan@example.com", password: "Haslo-testowe-123" };

describe("error outside the API client", () => {
  it("shows the message about an unexpected error and passes the error on to the console", async () => {
    const codeError = new TypeError("Cannot read properties of undefined");
    const form = useForm(loginSchema, () => Promise.reject(codeError));

    await expect(form.submit(VALUES)).rejects.toBe(codeError);
    expect(form.formError.value).toBe("Wystąpił nieprzewidziany błąd. Odśwież stronę.");
    expect(form.isSubmitting.value).toBe(false);
  });
});
