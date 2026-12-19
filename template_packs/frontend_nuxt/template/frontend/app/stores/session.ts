import type { User } from "~/types/user";

const TOKEN_STORAGE_KEY = "access_token";

const END_NOTICES = new Map<SessionEndReason, string>([
  ["expired", "Sesja wygasła. Zaloguj się ponownie."],
  ["inactive", INACTIVE_USER_MESSAGE],
]);

/**
 * Stan zalogowania i dane, które przechodzą na stronę logowania.
 * Token leży w `sessionStorage`, więc przeżywa odświeżenie strony, a znika razem z kartą.
 */
export const useSessionStore = defineStore("session", () => {
  const token = ref(sessionStorage.getItem(TOKEN_STORAGE_KEY));
  const user = ref<User | null>(null);
  const notice = ref<string | null>(null);
  const registeredEmail = ref("");

  /** Zapisuje token po udanym logowaniu i czyści to, co pokazywała strona logowania. */
  function start(newToken: string) {
    sessionStorage.setItem(TOKEN_STORAGE_KEY, newToken);
    token.value = newToken;
    notice.value = null;
    registeredEmail.value = "";
  }

  /**
   * Usuwa token razem z danymi użytkownika, żeby następna osoba w tej karcie nie zobaczyła danych poprzedniej.
   * Bez powodu, czyli przy wylogowaniu, strona logowania nie pokazuje komunikatu.
   */
  function end(reason?: SessionEndReason) {
    sessionStorage.removeItem(TOKEN_STORAGE_KEY);
    token.value = null;
    user.value = null;
    notice.value = (reason && END_NOTICES.get(reason)) ?? null;
  }

  /**
   * Zapisuje dane zalogowanego użytkownika pobrane z API.
   * Bez tokena nic nie zapisuje, bo odpowiedź może przyjść po wylogowaniu, zanim otworzy się strona logowania.
   */
  function setUser(newUser: User) {
    if (token.value) user.value = newUser;
  }

  /** Przekazuje stronie logowania komunikat i email nowego konta. */
  function finishRegistration(email: string) {
    notice.value = "Konto zostało utworzone. Zaloguj się.";
    registeredEmail.value = email;
  }

  /** Usuwa komunikat dla strony logowania, gdy użytkownik wysłał formularz. */
  function clearNotice() {
    notice.value = null;
  }

  return { token, user, notice, registeredEmail, start, end, setUser, finishRegistration, clearNotice };
});
