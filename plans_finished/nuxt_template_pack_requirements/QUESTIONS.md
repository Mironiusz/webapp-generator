# Pytania sprawdzające dokument `standard_nuxt.md`

Stan dokumentu: 2026-12-15

Pytania do kryterium K-3 z `PRD.md`. Powstały przed dokumentem, razem z planem. Agent w świeżym kontekście dostaje same pytania i listę plików, które wolno mu czytać: `standard_nuxt.md`, `docs/standards/` i `docs/phase-1-docs/`. Nie dostaje oczekiwanych odpowiedzi, `SHAPE.md` ani `PLAN.md`.

Odpowiedź jest zaliczona, gdy zgadza się z oczekiwaną i wskazuje sekcję dokumentu, z której wynika.

## Pytania

1. Dodajesz stronę `/notes` z listą notatek zalogowanego użytkownika. Jakie pliki tworzysz, gdzie, i które istniejące zmieniasz?
2. Użytkownik jest na `/notes`, a API odpowiada 401. Co widzi, co dzieje się z tokenem i gdzie trafia po ponownym zalogowaniu?
3. Użytkownik z ważnym tokenem odświeża stronę, a `/api/v1/auth/me` zwraca 403. Co widzi i co dzieje się z tokenem?
4. Użytkownik z tokenem odświeża chronioną stronę przy wyłączonym backendzie. Co widzi, który plik to pokazuje i co dzieje się z tokenem?
5. Po czym aplikacja odróżnia 401 ze złego hasła od 401 z wygasłej sesji?
6. Ktoś otwiera `/login?redirect=https://example.com` i loguje się poprawnie. Gdzie trafia?
7. Rejestracja się udała. Co widzi użytkownik i dlaczego jego email nie stoi w adresie strony?
8. Jakie są rodzaje testów, którą komendą odpalasz każdy z nich i czego nie wykryje żaden?
9. Jakie wersje Nuxta, TypeScriptu i Node.js w obrazie ma pack i dlaczego nie ma TypeScriptu 7?
10. Brakuje `NUXT_PUBLIC_API_BASE_URL`. Co się dzieje w kontenerze, a co przy `make run`?
11. `make security` zgłasza fałszywy alarm. Co robisz?
12. Formularz rejestracji przeszedł sprawdzenie pól, a backend odpowiedział 400. Co widzi użytkownik?
13. Użytkownik zostawił puste pole z nazwą użytkownika. Co wysyła formularz?
14. Dochodzi nowy kod błędu z API, który strona ma pokazać po swojemu. W którym pliku dopisujesz komunikat?
15. Pod jakimi adresami test happy path woła backend i frontend i dlaczego nie pod `localhost`?

## Oczekiwane odpowiedzi

1. Nowe: `app/pages/notes.vue` z `definePageMeta({ middleware: 'authenticated' })`, `app/types/note.ts` i test strony w `test/nuxt/`. Istniejących plików nie zmienia. Schemat w `app/schemas/` dochodzi dopiero przy formularzu.
2. Token znika, a `/login` pokazuje, że sesja wygasła. Po zalogowaniu wraca na `/notes`.
3. Token znika, a `/login` pokazuje, że konto jest nieaktywne.
4. Komunikat o braku połączenia i przycisk ponownej próby, z `app/layouts/default.vue`. Token zostaje.
5. Po tym, czy żądanie miało nagłówek `Authorization`. Rozstrzyga to klient HTTP w `app/utils/apiClient.ts`.
6. Na `/`, bo adres powrotu prowadzi tylko w obręb aplikacji.
7. Logowanie z wpisanym emailem i komunikatem, że konto powstało. Adres strony trafia do logu serwera, a danych użytkownika w logu nie ma (`standard_logging.md`).
8. `make test` sprawdza jednostki i strony na podstawionych odpowiedziach, `make test-integration` klienta HTTP z prawdziwym backendem, a `make happy-path` cały działający projekt. Żaden nie wykryje, że zbudowana strona nie uruchamia się w przeglądarce.
9. Nuxt 4.7.1, TypeScript 6.0.3 i Node.js 26. Siódemki nie obsługują `vue-tsc` ani parser lintera.
10. W kontenerze serwer nie startuje. `make run` kończy się błędem, gdy nie ma pliku `.env.local`, a gdy brakuje samej zmiennej, Nuxt tylko ostrzega.
11. Dopisuje wyjątek z powodem w konfiguracji narzędzia. Komentarzy wyłączających regułę nie ma.
12. Komunikat, że serwer odrzucił dane i trzeba sprawdzić pola, a formularz jest gotowy do ponownej próby.
13. Żądanie bez pola `username`.
14. W `app/utils/apiErrorMessage.ts`.
15. Pod `http://backend:8000` i `http://frontend:3000`, bo działa w kontenerze, a tam `localhost` to sam kontener testu.
