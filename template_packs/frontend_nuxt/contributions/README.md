## Frontend - Nuxt

Frontend to aplikacja Nuxt 4 w TypeScripcie, która działa w przeglądarce (SPA), a serwuje ją serwer Node. Ma rejestrację, logowanie, stronę z danymi konta, wylogowanie i stronę 404. Wspólny stan trzyma Pinia, formularze sprawdza Zod, a style to klasy Tailwind CSS.

Aplikacja jest pod `http://localhost:<FRONTEND_PORT>`, gdzie `FRONTEND_PORT` to port z głównego `.env`. Gdy backend nie działa, strony się otwierają. Brak połączenia strona po zalogowaniu pokazuje od razu, a logowanie i rejestracja dopiero po wysłaniu formularza. Szczegóły konfiguracji, zasady kodu i narzędzia opisuje [frontend/README.md](frontend/README.md).

### Struktura katalogu frontend

| Ścieżka            | Zawartość                                                           |
| ------------------ | ------------------------------------------------------------------- |
| `app/pages/`       | strony, po jednym pliku na adres                                    |
| `app/layouts/`     | układ stron po zalogowaniu oraz logowania i rejestracji             |
| `app/middleware/`  | strażnicy, którzy decydują o wejściu na stronę                      |
| `app/components/`  | pola formularzy                                                     |
| `app/composables/` | przebieg formularza                                                 |
| `app/schemas/`     | reguły pól formularzy                                               |
| `app/stores/`      | wspólny stan, obecnie sesja użytkownika                             |
| `app/plugins/`     | klient API dostępny na stronach jako `$api`                         |
| `app/types/`       | kształty danych z API                                               |
| `app/utils/`       | klient HTTP, komunikaty błędów i adres powrotu po zalogowaniu       |
| `app/error.vue`    | strona 404 i nieprzewidziany błąd                                   |
| `test/`            | testy w katalogach `unit/`, `nuxt/`, `integration/` i `happy-path/` |
| `nuxt.config.ts`   | konfiguracja aplikacji i zmienne środowiskowe                       |

### Rozszerzanie

Nowa strona to nowe pliki, bez zmian w istniejących:

1. Kształt danych z API w `app/types/<nazwa>.ts`.
2. Strona w `app/pages/<nazwa>.vue`, która pobiera dane przez `useAsyncData` i `$api`. Adres wynika z nazwy pliku, a dostęp po zalogowaniu daje linia `definePageMeta({ middleware: "authenticated" })`.
3. Test strony w `test/nuxt/<nazwa>.test.ts`.

Formularz ma dodatkowo schemat w `app/schemas/<nazwa>.ts` i korzysta z `useForm`. Gotowy kod strony z listą i jej testu jest w `frontend/README.md`, w sekcji Rozszerzanie.

Zmiana jest widoczna w Dockerze po kolejnym `docker compose up -d --build`.

### Komendy developerskie

| Komenda                           | Co robi                                                                               |
| --------------------------------- | ------------------------------------------------------------------------------------- |
| `docker compose logs -f frontend` | śledzi log serwera frontendu                                                          |
| `make install`                    | w katalogu `frontend` instaluje zależności dla narzędzi i `make run`                  |
| `make check`                      | w katalogu `frontend` uruchamia lint, typecheck i sprawdzenie zależności              |
| `make test`                       | w katalogu `frontend` uruchamia testy w kontenerze `frontend-test`                    |
| `make full-check`                 | w katalogu `frontend` uruchamia wszystkie sprawdzenia razem z testami                 |
| `make format`                     | w katalogu `frontend` formatuje kod ESLintem i Prettierem                             |
| `make run`                        | w katalogu `frontend` uruchamia frontend na hoście, po `docker compose stop frontend` |

Usługa `frontend-test` w `docker-compose.yml` służy tylko do testów i ma profil `test`, więc `docker compose up` jej nie uruchamia. Pełny spis komend `make` jest w `frontend/README.md`.
