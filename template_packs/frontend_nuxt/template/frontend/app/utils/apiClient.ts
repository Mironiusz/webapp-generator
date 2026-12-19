import { FetchError, ofetch } from "ofetch";
import type { FetchOptions } from "ofetch";

/** Powód, dla którego backend odrzucił sesję: nieważny token albo wyłączone konto. */
export type SessionEndReason = "expired" | "inactive";

type ApiErrorKind = "contract" | "server" | "no-response";

type ApiRequestOptions = Pick<FetchOptions<"json">, "method" | "body" | "query">;

type ApiClient = <T>(path: `/${string}`, options?: ApiRequestOptions) => Promise<T>;

interface ApiErrorDetails {
  kind: ApiErrorKind;
  source: unknown;
  status?: number;
  detail?: string;
}

interface ApiClientOptions {
  baseUrl: string;
  timeoutMs: number;
  getToken: () => string | null;
  onSessionEnd: (reason: SessionEndReason) => Promise<void> | void;
}

/**
 * Nieudane żądanie do API z rozpoznanym rodzajem błędu.
 * Pierwotny błąd stoi w `source`, a nie w `cause`, bo `useAsyncData` opakowuje błąd i zachowuje tylko jego `cause`.
 */
export class ApiError extends Error {
  readonly kind: ApiErrorKind;
  readonly source: unknown;
  readonly status?: number;
  readonly detail?: string;

  /** Treść błędu podaje tylko jego rodzaj, bo może trafić do konsoli przeglądarki. */
  constructor({ kind, source, status, detail }: ApiErrorDetails) {
    super(`Nieudane żądanie do API: ${kind}`);
    this.name = "ApiError";
    this.kind = kind;
    this.source = source;
    this.status = status;
    this.detail = detail;
  }
}

/** Zwraca `detail` z body błędu albo undefined, gdy body nie ma kształtu z kontraktu. */
function getDetail(body: unknown): string | undefined {
  if (typeof body !== "object" || body === null || !("detail" in body)) return undefined;

  return typeof body.detail === "string" ? body.detail : undefined;
}

/**
 * Rozpoznaje rodzaj błędu po odpowiedzi.
 * Połączenie zerwane w trakcie czytania body kończy się błędem innym niż `FetchError`, więc każdy błąd bez odpowiedzi znaczy to samo.
 */
function toApiError(source: unknown): ApiError {
  if (!(source instanceof FetchError) || !source.response) return new ApiError({ kind: "no-response", source });

  const { status } = source.response;
  const detail = getDetail(source.data);
  if (status >= 500 || detail === undefined) return new ApiError({ kind: "server", source, status });

  return new ApiError({ kind: "contract", source, status, detail });
}

/** Zwraca powód odrzucenia sesji albo undefined, gdy błąd nie dotyczy sesji. */
function getSessionEndReason(error: ApiError): SessionEndReason | undefined {
  if (error.status === 401) return "expired";

  return error.detail === "Inactive user" ? "inactive" : undefined;
}

/**
 * Tworzy funkcję, która wysyła żądanie do API i zwraca body odpowiedzi, a każdą porażkę zgłasza jako `ApiError`.
 * Limit czasu obejmuje też czytanie body, dlatego jest sygnałem, a nie opcją `timeout`, która działa tylko do nadejścia nagłówków.
 * Błąd sesji zgłasza tylko żądanie wysłane z tokenem, który jest nadal bieżący.
 * Bez tokena 401 i 403 są odpowiedzią na złe dane logowania, a po wylogowaniu albo zalogowaniu innej osoby odpowiedź dotyczy sesji, której już nie ma.
 */
export function createApiClient({ baseUrl, timeoutMs, getToken, onSessionEnd }: ApiClientOptions): ApiClient {
  return async <T>(path: `/${string}`, options: ApiRequestOptions = {}) => {
    const token = getToken();

    try {
      return await ofetch<T>(path, {
        ...options,
        baseURL: baseUrl,
        headers: token ? { Authorization: `Bearer ${token}` } : undefined,
        retry: 0,
        signal: AbortSignal.timeout(timeoutMs),
      });
    } catch (error) {
      const apiError = toApiError(error);
      const reason = getSessionEndReason(apiError);
      if (reason && token && token === getToken()) await onSessionEnd(reason);

      throw apiError;
    }
  };
}
