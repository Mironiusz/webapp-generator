import { ApiError } from "./apiClient";

/** Komunikat wspólny dla odrzuconego logowania i dla sesji zakończonej po wyłączeniu konta. */
export const INACTIVE_USER_MESSAGE = "Konto jest nieaktywne.";

/** Komunikat dla błędu w kodzie aplikacji, wspólny dla formularzy i strony błędu. */
export const UNEXPECTED_ERROR_MESSAGE = "Wystąpił nieprzewidziany błąd. Odśwież stronę.";

const SERVER_ERROR_MESSAGE = "Wystąpił błąd serwera. Spróbuj ponownie za chwilę.";

const NO_RESPONSE_MESSAGE = "Brak połączenia z serwerem. Spróbuj ponownie za chwilę.";

const DETAIL_MESSAGES = new Map([
  ["Invalid credentials", "Nieprawidłowy email lub hasło."],
  ["Inactive user", INACTIVE_USER_MESSAGE],
  ["User already exists", "Konto z takim emailem lub nazwą użytkownika już istnieje."],
  ["Invalid request data", "Serwer odrzucił dane. Sprawdź pola formularza i spróbuj ponownie."],
]);

/** Wyjmuje `ApiError` z błędu albo z jego `cause`, bo `useAsyncData` opakowuje błąd z funkcji, która pobiera dane. */
function findApiError(error: unknown): ApiError | undefined {
  if (error instanceof ApiError) return error;

  return error instanceof Error && error.cause instanceof ApiError ? error.cause : undefined;
}

/**
 * Zwraca tekst, który użytkownik widzi po nieudanym żądaniu do API.
 * Tekst zależy od `detail`, bo kontrakt ma w nim stałe wartości. Nieznane `detail` dostaje tekst o błędzie serwera, a błąd spoza klienta API tekst o nieprzewidzianym błędzie.
 */
export function getApiErrorMessage(error: unknown): string {
  const apiError = findApiError(error);
  if (!apiError) return UNEXPECTED_ERROR_MESSAGE;
  if (apiError.kind === "no-response") return NO_RESPONSE_MESSAGE;

  return DETAIL_MESSAGES.get(apiError.detail ?? "") ?? SERVER_ERROR_MESSAGE;
}
