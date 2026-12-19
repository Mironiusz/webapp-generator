import { vi } from "vitest";

import { createApiClient } from "../../app/utils/apiClient";

/**
 * Tworzy klienta API z podanym tokenem i atrapą, która zapisuje koniec sesji.
 * Token stoi w zwróconym obiekcie `session`, więc test może go zmienić między żądaniami albo zanim przyjdzie odpowiedź.
 */
export function createClient(baseUrl: string, { token = null, timeoutMs = 5000 }: { token?: string | null; timeoutMs?: number } = {}) {
  const session = { token };
  const onSessionEnd = vi.fn();

  return { api: createApiClient({ baseUrl, timeoutMs, getToken: () => session.token, onSessionEnd }), onSessionEnd, session };
}
