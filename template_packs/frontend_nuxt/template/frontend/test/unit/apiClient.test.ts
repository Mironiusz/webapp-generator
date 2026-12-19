import { once } from "node:events";
import { createServer } from "node:http";
import type { IncomingMessage, Server, ServerResponse } from "node:http";
import type { AddressInfo } from "node:net";
import { text } from "node:stream/consumers";

import { afterEach, describe, expect, it } from "vitest";

import { createClient } from "../fixtures/apiClient";
import {
  createInactiveUserResponse,
  createInvalidCredentialsResponse,
  createInvalidRequestResponse,
  createJsonResponse,
  createNotAuthenticatedResponse,
  createServerErrorResponse,
  createTokenResponse,
  createUser,
  createUserExistsResponse,
  LOGIN_PATH,
  ME_PATH,
} from "../fixtures/apiResponses";

const CREDENTIALS = { email: "jan@example.com", password: "Haslo-testowe-123" };
const TOKEN = "token-testowy";

type ApiHandler = (request: IncomingMessage, response: ServerResponse) => Promise<void> | void;

interface ReceivedRequest {
  method?: string;
  path?: string;
  authorization?: string;
  body: string;
}

const servers: Server[] = [];

/** Uruchamia lokalny serwer w miejscu API i zwraca jego adres razem z listą odebranych żądań. */
async function startApi(handler: ApiHandler) {
  const requests: ReceivedRequest[] = [];
  const server = createServer(async (request, response) => {
    const { method, url: path, headers } = request;
    requests.push({ method, path, authorization: headers.authorization, body: await text(request) });
    await handler(request, response);
  });
  servers.push(server);
  server.listen(0, "127.0.0.1");
  await once(server, "listening");

  return { baseUrl: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, requests };
}

/** Odsyła przez serwer podaną odpowiedź, razem ze statusem i nagłówkami. */
async function writeResponse(response: ServerResponse, apiResponse: Response) {
  const body = await apiResponse.clone().text();
  response.writeHead(apiResponse.status, Object.fromEntries(apiResponse.headers)).end(body);
}

/** Uruchamia API, które na każde żądanie odsyła podaną odpowiedź. */
function startApiWithResponse(apiResponse: Response) {
  return startApi((_request, response) => writeResponse(response, apiResponse));
}

/** Wysyła nagłówki i początek body, więc klient czeka na resztę odpowiedzi. */
function sendPartialBody(response: ServerResponse) {
  response.writeHead(200, { "Content-Type": "application/json", "Content-Length": "100" });
  response.write('{"id":');
}

afterEach(() => {
  for (const server of servers.splice(0)) {
    server.closeAllConnections();
    server.close();
  }
});

describe("KA-COMM-01: successful request", () => {
  it("sends the body as JSON and returns the response body", async () => {
    const { baseUrl, requests } = await startApiWithResponse(createTokenResponse(TOKEN));
    const { api } = createClient(baseUrl);

    const body = await api(LOGIN_PATH, { method: "POST", body: CREDENTIALS });

    expect(body).toEqual({ access_token: TOKEN, token_type: "bearer" });
    expect(requests).toEqual([{ method: "POST", path: LOGIN_PATH, authorization: undefined, body: JSON.stringify(CREDENTIALS) }]);
  });

  it("sends the token in the Authorization header", async () => {
    const { baseUrl, requests } = await startApiWithResponse(createJsonResponse(200, createUser()));
    const { api } = createClient(baseUrl, { token: TOKEN });

    expect(await api(ME_PATH)).toEqual(createUser());
    expect(requests).toEqual([{ method: "GET", path: ME_PATH, authorization: `Bearer ${TOKEN}`, body: "" }]);
  });
});

describe("KA-API-14: error described by the contract", () => {
  it.each([
    { response: createInvalidRequestResponse(), status: 400, detail: "Invalid request data" },
    { response: createInvalidCredentialsResponse(), status: 401, detail: "Invalid credentials" },
    { response: createInactiveUserResponse(), status: 403, detail: "Inactive user" },
    { response: createUserExistsResponse(), status: 409, detail: "User already exists" },
  ])("keeps status $status and its detail", async ({ response, status, detail }) => {
    const { baseUrl } = await startApiWithResponse(response);
    const { api } = createClient(baseUrl);

    await expect(api(LOGIN_PATH, { method: "POST", body: CREDENTIALS })).rejects.toMatchObject({ name: "ApiError", kind: "contract", status, detail });
  });
});

describe("response outside the contract", () => {
  it.each([
    { name: "a server error", response: createServerErrorResponse(), status: 500 },
    { name: "an HTML error page", response: new Response("<h1>Bad gateway</h1>", { status: 502, headers: { "Content-Type": "text/html" } }), status: 502 },
    { name: "an error without detail", response: createJsonResponse(404, { message: "Not found" }), status: 404 },
    { name: "detail that is not a text", response: createJsonResponse(422, { detail: [{ msg: "Field required" }] }), status: 422 },
  ])("reports $name as a server failure", async ({ response, status }) => {
    const { baseUrl } = await startApiWithResponse(response);
    const { api } = createClient(baseUrl);

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "server", status, detail: undefined });
  });
});

describe("no response", () => {
  it("reports a stopped backend", async () => {
    const { baseUrl } = await startApiWithResponse(createServerErrorResponse());
    servers.splice(0).forEach((server) => server.close());
    const { api } = createClient(baseUrl);

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "no-response", status: undefined });
  });

  it("reports a connection closed before the response", async () => {
    const { baseUrl } = await startApi((request) => void request.socket.destroy());
    const { api } = createClient(baseUrl);

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "no-response", status: undefined });
  });

  it("reports a connection closed in the middle of the body", async () => {
    const { baseUrl } = await startApi((request, response) => {
      sendPartialBody(response);
      setImmediate(() => request.socket.destroy());
    });
    const { api } = createClient(baseUrl);

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "no-response", status: undefined });
  });

  it("stops waiting for a response after the time limit", async () => {
    const { baseUrl } = await startApi(() => undefined);
    const { api } = createClient(baseUrl, { timeoutMs: 100 });

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "no-response", status: undefined });
  });

  it("stops waiting for the rest of the body after the time limit", async () => {
    const { baseUrl } = await startApi((_request, response) => sendPartialBody(response));
    const { api } = createClient(baseUrl, { timeoutMs: 100 });

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError", kind: "no-response", status: undefined });
  });
});

describe("retries", () => {
  it("sends a failed read only once", async () => {
    const { baseUrl, requests } = await startApiWithResponse(createServerErrorResponse());
    const { api } = createClient(baseUrl);

    await expect(api(ME_PATH)).rejects.toMatchObject({ kind: "server" });
    expect(requests).toHaveLength(1);
  });

  it("sends a failed write only once", async () => {
    const { baseUrl, requests } = await startApiWithResponse(createServerErrorResponse());
    const { api } = createClient(baseUrl);

    await expect(api(LOGIN_PATH, { method: "POST", body: CREDENTIALS })).rejects.toMatchObject({ kind: "server" });
    expect(requests).toHaveLength(1);
  });
});

describe("KA-API-04, KA-API-13: end of the session", () => {
  it.each([
    { name: "an invalid token", response: createNotAuthenticatedResponse(), reason: "expired" },
    { name: "an inactive user", response: createInactiveUserResponse(), reason: "inactive" },
  ])("ends the session after $name", async ({ response, reason }) => {
    const { baseUrl } = await startApiWithResponse(response);
    const { api, onSessionEnd } = createClient(baseUrl, { token: TOKEN });

    await expect(api(ME_PATH)).rejects.toMatchObject({ kind: "contract" });
    expect(onSessionEnd.mock.calls).toEqual([[reason]]);
  });

  it.each([
    { name: "a rejected login", token: null, response: createInvalidCredentialsResponse() },
    { name: "a login of an inactive user", token: null, response: createInactiveUserResponse() },
    { name: "a forbidden resource", token: TOKEN, response: createJsonResponse(403, { detail: "Not enough permissions" }) },
    { name: "a server error", token: TOKEN, response: createServerErrorResponse() },
  ])("keeps the session after $name", async ({ token, response }) => {
    const { baseUrl } = await startApiWithResponse(response);
    const { api, onSessionEnd } = createClient(baseUrl, { token });

    await expect(api(ME_PATH)).rejects.toMatchObject({ name: "ApiError" });
    expect(onSessionEnd).not.toHaveBeenCalled();
  });

  it("keeps the session when the backend does not respond", async () => {
    const { baseUrl } = await startApi((request) => void request.socket.destroy());
    const { api, onSessionEnd } = createClient(baseUrl, { token: TOKEN });

    await expect(api(ME_PATH)).rejects.toMatchObject({ kind: "no-response" });
    expect(onSessionEnd).not.toHaveBeenCalled();
  });

  it.each([
    { rejection: "an invalid token", change: "a logout", newToken: null, response: createNotAuthenticatedResponse() },
    { rejection: "an invalid token", change: "a login of another user", newToken: "token-innej-osoby", response: createNotAuthenticatedResponse() },
    { rejection: "an inactive user", change: "a login of another user", newToken: "token-innej-osoby", response: createInactiveUserResponse() },
  ])("keeps the current session when $rejection is reported after $change", async ({ newToken, response }) => {
    const { baseUrl } = await startApi(async (_request, serverResponse) => {
      client.session.token = newToken;
      await writeResponse(serverResponse, response);
    });
    const client = createClient(baseUrl, { token: TOKEN });

    await expect(client.api(ME_PATH)).rejects.toMatchObject({ kind: "contract" });
    expect(client.onSessionEnd).not.toHaveBeenCalled();
  });
});
