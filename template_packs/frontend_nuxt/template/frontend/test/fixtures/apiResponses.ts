import type { User } from "../../app/types/user";

export const REGISTER_PATH = "/api/v1/auth/register";
export const LOGIN_PATH = "/api/v1/auth/login";
export const ME_PATH = "/api/v1/auth/me";

/** Buduje odpowiedź API z podanym statusem i body zapisanym jako JSON. */
export function createJsonResponse(status: number, body: unknown, headers: Record<string, string> = {}): Response {
  return Response.json(body, { status, headers });
}

/** Użytkownik bez nazwy, a podane pola zastępują domyślne. */
export function createUser(fields: Partial<User> = {}): User {
  return { id: 1, username: null, email: "jan@example.com", is_active: true, ...fields };
}

/** Odpowiedź na udane logowanie. */
export function createTokenResponse(token: string): Response {
  return createJsonResponse(200, { access_token: token, token_type: "bearer" });
}

/** Odpowiedź na dane, które naruszają reguły pól. */
export function createInvalidRequestResponse(): Response {
  return createJsonResponse(400, { detail: "Invalid request data" });
}

/** Odpowiedź na logowanie złym hasłem albo nieznanym emailem. */
export function createInvalidCredentialsResponse(): Response {
  return createUnauthorizedResponse("Invalid credentials");
}

/** Odpowiedź chronionego endpointu na nieważny token. */
export function createNotAuthenticatedResponse(): Response {
  return createUnauthorizedResponse("Not authenticated");
}

/** Odpowiedź dla wyłączonego konta, taka sama przy logowaniu i w chronionym endpoincie. */
export function createInactiveUserResponse(): Response {
  return createJsonResponse(403, { detail: "Inactive user" });
}

/** Odpowiedź na rejestrację z zajętym emailem albo nazwą. */
export function createUserExistsResponse(): Response {
  return createJsonResponse(409, { detail: "User already exists" });
}

/** Odpowiedź na nieobsłużony błąd backendu. */
export function createServerErrorResponse(): Response {
  return createJsonResponse(500, { detail: "Internal server error" });
}

/** Każda odpowiedź 401 ma w kontrakcie nagłówek `WWW-Authenticate`. */
function createUnauthorizedResponse(detail: string): Response {
  return createJsonResponse(401, { detail }, { "WWW-Authenticate": "Bearer" });
}
