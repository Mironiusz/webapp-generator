import { createPinia } from "pinia";
import { beforeEach, describe, expect, it } from "vitest";

import { createUser } from "../fixtures/apiResponses";

const TOKEN = "token-testowy";

/** Tworzy magazyn od nowa, tak jak po odświeżeniu strony, które zostawia tylko `sessionStorage`. */
function createSession() {
  return useSessionStore(createPinia());
}

beforeEach(() => sessionStorage.clear());

describe("token", () => {
  it("survives a page reload", () => {
    createSession().start(TOKEN);

    expect(createSession().token).toBe(TOKEN);
  });

  it("does not come back after the session ends", () => {
    const session = createSession();
    session.start(TOKEN);

    session.end();

    expect(session.token).toBeNull();
    expect(sessionStorage).toHaveLength(0);
    expect(createSession().token).toBeNull();
  });
});

describe("end of the session", () => {
  it("clears the user together with the token", () => {
    const session = createSession();
    session.start(TOKEN);
    session.setUser(createUser());

    session.end("expired");

    expect(session.$state).toMatchObject({ token: null, user: null });
  });

  it.each([
    { name: "an expired token", reason: "expired", notice: "Sesja wygasła. Zaloguj się ponownie." },
    { name: "an inactive user", reason: "inactive", notice: "Konto jest nieaktywne." },
    { name: "a logout", reason: undefined, notice: null },
  ] as const)("sets the notice for $name", ({ reason, notice }) => {
    const session = createSession();
    session.start(TOKEN);

    session.end(reason);

    expect(session.notice).toBe(notice);
  });

  it("removes the previous notice on logout", () => {
    const session = createSession();
    session.end("expired");

    session.end();

    expect(session.notice).toBeNull();
  });
});

describe("login after registration", () => {
  it("passes the notice and the email to the login page", () => {
    const session = createSession();

    session.finishRegistration("jan@example.com");

    expect(session.$state).toMatchObject({ token: null, notice: "Konto zostało utworzone. Zaloguj się.", registeredEmail: "jan@example.com" });
  });

  it("clears the notice and the email after login", () => {
    const session = createSession();
    session.finishRegistration("jan@example.com");

    session.start(TOKEN);

    expect(session.$state).toMatchObject({ token: TOKEN, notice: null, registeredEmail: "" });
  });
});
