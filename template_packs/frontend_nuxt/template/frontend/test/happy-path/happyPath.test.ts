import { describe, expect, it, vi } from "vitest";

import type { AccessToken, User } from "../../app/types/user";
import { createClient } from "../fixtures/apiClient";
import { LOGIN_PATH, ME_PATH, REGISTER_PATH } from "../fixtures/apiResponses";
import { createRegistrationData, getRunningProject } from "../fixtures/runningProject";

const FRONTEND_START_TIMEOUT_MS = 30_000;

const { BACKEND_URL, FRONTEND_URL, BACKEND_PORT, FRONTEND_PORT } = getRunningProject();

const FRONTEND_ORIGIN = `http://localhost:${FRONTEND_PORT}`;

/** Pobiera stronę z kontenera frontendu. Czeka na nią, bo frontend może wstać później niż backend. */
async function fetchFrontendPage() {
  const response = await vi.waitFor(() => fetch(FRONTEND_URL), { timeout: FRONTEND_START_TIMEOUT_MS, interval: 500 });

  return { status: response.status, html: await response.text() };
}

describe("KA-TEST-06: happy path", () => {
  it("serves a page with the API address on the host port", { timeout: FRONTEND_START_TIMEOUT_MS + 5000 }, async () => {
    const { status, html } = await fetchFrontendPage();

    expect(status).toBe(200);
    expect(html).toContain(`"http://localhost:${BACKEND_PORT}"`);
  });

  it("registers a user, logs in and fetches the user data", async () => {
    const { api, session } = createClient(BACKEND_URL);
    const { email, username, password } = createRegistrationData();

    await api(REGISTER_PATH, { method: "POST", body: { email, username, password } });
    const { access_token: token } = await api<AccessToken>(LOGIN_PATH, { method: "POST", body: { email, password } });
    session.token = token;

    expect(await api<User>(ME_PATH)).toEqual({ id: expect.any(Number), username, email, is_active: true });
  });

  it("lets the browser read API responses on the frontend page", async () => {
    const response = await fetch(`${BACKEND_URL}${ME_PATH}`, { headers: { Origin: FRONTEND_ORIGIN } });

    expect(response.status).toBe(401);
    expect(response.headers.get("Access-Control-Allow-Origin")).toBe(FRONTEND_ORIGIN);
  });

  it.each([
    { name: "JSON data", path: LOGIN_PATH, method: "POST", header: "content-type" },
    { name: "the token", path: ME_PATH, method: "GET", header: "authorization" },
  ])("lets the browser send $name from the frontend page", async ({ path, method, header }) => {
    const response = await fetch(`${BACKEND_URL}${path}`, {
      method: "OPTIONS",
      headers: { Origin: FRONTEND_ORIGIN, "Access-Control-Request-Method": method, "Access-Control-Request-Headers": header },
    });

    expect(response.ok).toBe(true);
    expect(response.headers.get("Access-Control-Allow-Origin")).toBe(FRONTEND_ORIGIN);
    expect(response.headers.get("Access-Control-Allow-Headers")?.toLowerCase()).toContain(header);
  });
});
