import { z } from "zod";

const REQUIRED_MESSAGE = "To pole jest wymagane.";

const PASSWORD_LENGTH_MESSAGE = "Hasło musi mieć od 8 do 128 znaków.";

const USERNAME_LENGTH_MESSAGE = "Nazwa użytkownika musi mieć od 3 do 64 znaków.";

const emailSchema = z.string().min(1, REQUIRED_MESSAGE).max(254, "Email może mieć najwyżej 254 znaki.").pipe(z.email("Podaj poprawny adres email."));

const passwordSchema = z.string().min(1, REQUIRED_MESSAGE).min(8, PASSWORD_LENGTH_MESSAGE).max(128, PASSWORD_LENGTH_MESSAGE);

const usernameSchema = z
  .string()
  .transform((value) => value || undefined)
  .pipe(z.string().min(3, USERNAME_LENGTH_MESSAGE).max(64, USERNAME_LENGTH_MESSAGE).optional());

/** Dane logowania. Backend odpowiada 400 także przy logowaniu, więc pola mają te same reguły co przy rejestracji. */
export const loginSchema = z.object({ email: emailSchema, password: passwordSchema });

/** Dane rejestracji. Puste `username` znika z wyniku, bo backend odrzuca pusty tekst. */
export const registerSchema = z.object({ email: emailSchema, username: usernameSchema, password: passwordSchema });
