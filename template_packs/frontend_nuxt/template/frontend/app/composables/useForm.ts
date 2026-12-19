import type { z } from "zod";

/** Zbiera pierwszy błąd każdego pola, bo pole pokazuje tylko jeden, w kolejności reguł ze schematu. */
function getFieldErrors(error: z.ZodError | undefined) {
  const fieldErrors = new Map<string, string>();
  for (const { path, message } of error?.issues ?? []) {
    const [field] = path;
    if (typeof field === "string" && !fieldErrors.has(field)) fieldErrors.set(field, message);
  }

  return fieldErrors;
}

/**
 * Prowadzi formularz od sprawdzenia pól do wyniku wysłania. Strona podaje schemat i to, co robi z poprawnymi danymi.
 * Błąd z wysłania zamienia na komunikat. Błąd inny niż `ApiError` rzuca potem dalej, bo to błąd w kodzie i ma trafić do konsoli.
 */
export function useForm<Schema extends z.ZodType>(schema: Schema, send: (data: z.output<Schema>) => Promise<void>) {
  const fieldErrors = ref(new Map<string, string>());
  const formError = ref<string | null>(null);
  const isSubmitting = ref(false);

  /** Sprawdza pola i wysyła dane. Pomija wysłanie, gdy poprzednie jeszcze trwa, bo blokada przycisku nie zatrzyma drugiego Entera. */
  async function submit(values: z.input<Schema>) {
    if (isSubmitting.value) return;

    const result = schema.safeParse(values);
    fieldErrors.value = getFieldErrors(result.error);
    if (!result.success) return;

    formError.value = null;
    isSubmitting.value = true;
    try {
      await send(result.data);
    } catch (error) {
      formError.value = getApiErrorMessage(error);
      if (!(error instanceof ApiError)) throw error;
    } finally {
      isSubmitting.value = false;
    }
  }

  /** Usuwa błąd pola, gdy użytkownik je poprawia. */
  function clearFieldError(field: string) {
    fieldErrors.value.delete(field);
  }

  return { fieldErrors, formError, isSubmitting, submit, clearFieldError };
}
