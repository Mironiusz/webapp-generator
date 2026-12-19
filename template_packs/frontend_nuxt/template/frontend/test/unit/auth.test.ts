import { describe, expect, it } from "vitest";
import type { z } from "zod";

import { loginSchema, registerSchema } from "../../app/schemas/auth";

const EMAIL = "jan@example.com";
const PASSWORD = "Haslo-testowe-123";
const EMAIL_WITH_254_CHARACTERS = `${"a".repeat(64)}@${"b".repeat(63)}.${"c".repeat(63)}.${"d".repeat(57)}.com`;
const EMAIL_WITH_255_CHARACTERS = `${"a".repeat(64)}@${"b".repeat(63)}.${"c".repeat(63)}.${"d".repeat(58)}.com`;
const PASSWORD_WITH_4_EMOJI = "\u{1F600}".repeat(4);

const REQUIRED = "To pole jest wymagane.";
const INVALID_EMAIL = "Podaj poprawny adres email.";
const TOO_LONG_EMAIL = "Email może mieć najwyżej 254 znaki.";
const PASSWORD_LENGTH = "Hasło musi mieć od 8 do 128 znaków.";
const USERNAME_LENGTH = "Nazwa użytkownika musi mieć od 3 do 64 znaków.";

const REGISTER_VALUES = { email: EMAIL, username: "", password: PASSWORD };

const FORMS = [
  { source: "KA-API-03", name: "login", schema: loginSchema, values: { email: EMAIL, password: PASSWORD } },
  { source: "KA-API-08", name: "register", schema: registerSchema, values: REGISTER_VALUES },
];

/** Zwraca pierwszy błąd pola, czyli ten, który formularz pokazuje przy polu. */
function getFirstError(schema: z.ZodType, values: object, field: string) {
  return schema.safeParse(values).error?.issues.find((issue) => issue.path[0] === field)?.message;
}

describe.each(FORMS)("$source: email in the $name form", ({ schema, values }) => {
  it.each([
    { name: "an empty email", email: "", error: REQUIRED },
    { name: "255 characters", email: EMAIL_WITH_255_CHARACTERS, error: TOO_LONG_EMAIL },
    { name: "255 characters without @", email: "a".repeat(255), error: TOO_LONG_EMAIL },
    { name: "an email without @", email: "bez-malpy", error: INVALID_EMAIL },
    { name: "an email without a domain", email: "jan@", error: INVALID_EMAIL },
    { name: "an email without a local part", email: "@example.com", error: INVALID_EMAIL },
  ])("rejects $name with the first rule it breaks", ({ email, error }) => {
    expect(getFirstError(schema, { ...values, email }, "email")).toBe(error);
  });

  it.each([
    { name: "a common email", email: EMAIL },
    { name: "254 characters", email: EMAIL_WITH_254_CHARACTERS },
  ])("accepts $name", ({ email }) => {
    expect(schema.safeParse({ ...values, email }).success).toBe(true);
  });
});

describe.each(FORMS)("$source: password in the $name form", ({ schema, values }) => {
  it.each([
    { name: "an empty password", password: "", error: REQUIRED },
    { name: "7 characters", password: "x".repeat(7), error: PASSWORD_LENGTH },
    { name: "129 characters", password: "x".repeat(129), error: PASSWORD_LENGTH },
    { name: "4 emoji", password: PASSWORD_WITH_4_EMOJI, error: PASSWORD_LENGTH },
  ])("rejects $name", ({ password, error }) => {
    expect(getFirstError(schema, { ...values, password }, "password")).toBe(error);
  });

  it.each([8, 128])("accepts %i characters", (length) => {
    expect(schema.safeParse({ ...values, password: "x".repeat(length) }).success).toBe(true);
  });
});

describe("KA-API-08: username in the register form", () => {
  it.each([2, 65])("rejects %i characters", (length) => {
    expect(getFirstError(registerSchema, { ...REGISTER_VALUES, username: "u".repeat(length) }, "username")).toBe(USERNAME_LENGTH);
  });

  it.each([3, 64])("accepts %i characters", (length) => {
    expect(registerSchema.parse({ ...REGISTER_VALUES, username: "u".repeat(length) }).username).toBe("u".repeat(length));
  });

  it("leaves an empty username out of the request data", () => {
    expect(JSON.stringify(registerSchema.parse(REGISTER_VALUES))).toBe(JSON.stringify({ email: EMAIL, password: PASSWORD }));
  });
});
