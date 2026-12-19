import { describe, expect, it } from "vitest";

import { registerSchema } from "../../app/schemas/auth";
import type { AccessToken, User } from "../../app/types/user";
import { createClient } from "../fixtures/apiClient";
import { LOGIN_PATH, ME_PATH, REGISTER_PATH } from "../fixtures/apiResponses";
import { createRegistrationData, getRunningProject } from "../fixtures/runningProject";

const { BACKEND_URL } = getRunningProject();

/** Rejestruje w działającym projekcie użytkownika, na którym pracuje test. Zwraca klienta bez tokena, wysłane dane i odpowiedź. */
async function registerUser() {
  const client = createClient(BACKEND_URL);
  const registrationData = createRegistrationData();
  const user = await client.api<User>(REGISTER_PATH, { method: "POST", body: registrationData });

  return { ...client, registrationData, user };
}

describe("KA-TEST-04, KA-COMM-01: registration", () => {
  it("returns the new user with the username", async () => {
    const { registrationData, user } = await registerUser();

    expect(user).toEqual({ id: expect.any(Number), username: registrationData.username, email: registrationData.email, is_active: true });
  });

  it("accepts the form data with an empty username", async () => {
    const { api } = createClient(BACKEND_URL);
    const formData = registerSchema.parse({ ...createRegistrationData(), username: "" });

    const user = await api<User>(REGISTER_PATH, { method: "POST", body: formData });

    expect(user).toEqual({ id: expect.any(Number), username: null, email: formData.email, is_active: true });
  });

  it("reports an email that is already taken", async () => {
    const { api, registrationData } = await registerUser();

    await expect(api(REGISTER_PATH, { method: "POST", body: { email: registrationData.email, password: registrationData.password } })).rejects.toMatchObject({
      name: "ApiError",
      kind: "contract",
      status: 409,
      detail: "User already exists",
    });
  });

  it("reports data that breaks the field rules", async () => {
    const { api } = createClient(BACKEND_URL);

    await expect(api(REGISTER_PATH, { method: "POST", body: { ...createRegistrationData(), password: "short" } })).rejects.toMatchObject({
      name: "ApiError",
      kind: "contract",
      status: 400,
      detail: "Invalid request data",
    });
  });
});

describe("KA-TEST-04, KA-COMM-01: login", () => {
  it("returns a token that gives access to the user data", async () => {
    const { api, session, registrationData, user } = await registerUser();

    const body = await api<AccessToken>(LOGIN_PATH, { method: "POST", body: { email: registrationData.email, password: registrationData.password } });
    session.token = body.access_token;

    expect(body).toEqual({ access_token: expect.any(String), token_type: "bearer" });
    expect(await api<User>(ME_PATH)).toEqual(user);
  });

  it("reports a wrong password without ending the session", async () => {
    const { api, onSessionEnd, registrationData } = await registerUser();

    await expect(api(LOGIN_PATH, { method: "POST", body: { email: registrationData.email, password: "Inne-haslo-123" } })).rejects.toMatchObject({
      name: "ApiError",
      kind: "contract",
      status: 401,
      detail: "Invalid credentials",
    });
    expect(onSessionEnd).not.toHaveBeenCalled();
  });
});

describe("KA-TEST-04, KA-COMM-01: user data without access", () => {
  it.each([
    { name: "ends the session after an invalid token", token: "token-testowy", reasons: [["expired"]] },
    { name: "has no session to end without a token", token: null, reasons: [] },
  ])("$name", async ({ token, reasons }) => {
    const { api, onSessionEnd } = createClient(BACKEND_URL, { token });

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "contract", status: 401, detail: "Not authenticated" });
    expect(onSessionEnd.mock.calls).toEqual(reasons);
  });
});
