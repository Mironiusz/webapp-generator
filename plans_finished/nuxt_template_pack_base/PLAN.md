# Plan: implementacja template packa Nuxta

Stan dokumentu: 2026-12-15

## Cel

Pack `frontend_nuxt` dostaje kod aplikacji, testy, obraz, contributions i README, a projekt wygenerowany z packiem FastAPI działa w całości. Zakres i kryteria są w `PRD.md`, teksty ekranów w `SHAPE.md`, a reguły kodu w `standard_nuxt.md`. Plan podaje to, czego te dokumenty nie rozstrzygają: pliki, kolejność i sposób sprawdzenia.

## Fakty

Wszystkie ustalenia są z 2026-12-15. `standard_nuxt.md` to dalej SN, a `REVIEW.md` inicjatywy `nuxt_template_pack_requirements` to RQ. Dokumentację Nuxta agent czytał z tagu `v4.7.1`, katalog `docs/` w `github.com/nuxt/nuxt`, dalej jako `nuxt:<plik>`.

### Repozytorium i generator

- F-1. W packu są `manifest.yaml`, SN, `contributions/docker-compose.yml` z samą usługą `frontend` i dwa pliki `.example`. Źródło: `git ls-files template_packs/frontend_nuxt`.
- F-2. Planner bierze pliki części widziane przez gita, także nowe i niedodane do indeksu, i pomija deweloperski `docker-compose.yml`. `node_modules/` ignoruje główny `.gitignore`, a `.nuxt/` i `.output/` dopiero `.gitignore` części. Źródło: `generator/planning/planner.py:18`, `generator/planning/planner.py:21`, `.gitignore`.
- F-3. W `contributions/` mogą leżeć tylko `docker-compose.yml` i `README.md`. Inny plik kończy planowanie błędem. Źródło: `4-architektura.md` rozdz. 11.5, `generator/planning/planner.py:104`.
- F-4. Generator uruchamia się przez `python main.py <plik>`. Sprawdza, czy porty są wolne, a niepusty katalog projektu zastępuje tylko z `--force`. Źródło: `generator/cli/arguments.py:19`, `generator/configuration/validation.py:105` i `:112`.
- F-5. `README_OUTRO` nadal nie ma `make test-integration`. Źródło: `generator/settings/readme.py:53`.
- F-6. Dokumenty fazy 1 mają już cel `test-integration`, port 8000 w kontenerze backendu i miejsce tych testów w weryfikacji. Źródło: `4-architektura.md` rozdz. 13.4, 13.7.2, 14.3 i 15.
- F-7. Testy generatora przechodzą. W drzewie są moje niezacommitowane zmiany w `generator/`, `tests/`, `pyproject.toml`, `BACKLOG.md` i `4-architektura.md`. Źródło: `venv/Scripts/python -m pytest`, `git status`.
- F-8. W packu FastAPI czas życia tokena ustawia `AUTH__TOKEN_LIFETIME_MIN`, co najmniej 1 minuta, a konto wyłącza kolumna `is_active` w tabeli `users` w bazie `/var/lib/backend/app.db`. Źródło: `app/core/config.py:72`, `app/modules/users/models.py:11` i `:17`, `contributions/docker-compose.yml:9`.
- F-9. Katalogu `projekt_testowy`, o którym mówi `SHAPE.md`, już nie ma w `C:\wju\MyProjects`. Źródło: listing katalogu.
- F-10. Hook blokuje kasowanie plików `.env`, wypisanie ich zawartości i komendy powłoki, które wymieniają taki plik obok polecenia czytającego. Plik z takim tekstem trzeba zapisać narzędziem do edycji. Źródło: `.claude/hooks/block_dangerous_commands.py:15`, zablokowana komenda z tej sesji.
- F-11. Główny prettier pomija `template_packs/`, więc markdown packa sprawdza się osobno. Źródło: `.prettierignore`, `standard_formatting.md`, sekcja Markdown.

### Paczki

- F-12. Wersje z SN rozdz. 5 są nadal najnowsze. Wyjątki to TypeScript (7.0.2) i `@testing-library/dom` (10.4.2), celowo trzymane niżej. Źródło: `npm view <paczka> version` dla każdej z 25 paczek.
- F-13. Cały zestaw z `overrides` instaluje się przez npm 12.2.0, `npm audit` zgłasza 0 podatności, a `@testing-library/dom` jest w jednej wersji. Źródło: `npm install --ignore-scripts`, `npm audit`, `npm ls @testing-library/dom`.
- F-14. `npm install --package-lock-only` kończy się błędem `EALLOWREMOTE`, bo npm 12 domyślnie ma `allow-remote=none` i potyka się o opcjonalną paczkę Tailwinda. Zwykła instalacja działa. Źródło: ta sama próba, dokumentacja npm 12, `allow-remote`.

### Nuxt

- F-15. Tytuł aplikacji stoi w `app.head` w `nuxt.config.ts`. Szablon w postaci funkcji nie może tam stać, napis może. Źródło: `nuxt:1.getting-started/10.seo-meta.md`, sekcje Nuxt Config i Title Template.
- F-16. `error.vue` nie jest stroną: dostaje prop `error` i nie może mieć `definePageMeta`. W przeglądarce pokazuje się dla nieznanego adresu i dla błędu z `fatal: true`. Źródło: `nuxt:2.directory-structure/1.app/3.error.md`, `nuxt:1.getting-started/14.error-handling.md`.
- F-17. Layout musi mieć jeden element główny, którym nie może być `<slot />`. Strażnik zwraca wynik `navigateTo` i korzysta z parametru `to`, a nie z `useRoute`. Źródło: `nuxt:2.directory-structure/1.app/1.layouts.md`, `nuxt:2.directory-structure/1.app/1.middleware.md`.
- F-18. `renderSuspended(App, { route })` uruchamia w teście całą aplikację razem z routingiem, a Testing Library wymaga `globals: true`, żeby sprzątać po teście. Źródło: `nuxt:1.getting-started/19.testing.md`.

### Próbny projekt z tej sesji

Projekt stał w katalogu tymczasowym, w wersjach z SN rozdz. 5, na Node.js 24.18. Numeracja idzie dalej po P-29 z RQ.

- P-30. Szablon `%s - Aplikacja` daje tytuł `- Aplikacja` w HTML z serwera i przy nieprzewidzianym błędzie. Szablon `%s %separator %siteName` z `templateParams` daje w tych miejscach `Aplikacja`, a na stronach `Twoje konto - Aplikacja`. Sprawdzone w przeglądarce i w teście.
- P-31. `NuxtLink` w `error.vue` czyści błąd i otwiera `/`, bez `clearError`. Przy nieznanym adresie sam Nuxt wpisuje do konsoli `NUXT_E1005`.
- P-32. `nuxt typecheck` wymaga w katalogu części pliku `tsconfig.json` z odwołaniami do czterech plików z `.nuxt/`. SN o nim nie mówi. Test, który importuje `it` i `expect` z `vitest`, nie potrzebuje dodatkowych typów.
- P-33. `docker compose run frontend-test` działa bez plików środowiskowych usługi `frontend`, a `docker compose config` i `up` kończą się wtedy błędem.
- P-34. Klient HTTP bez użycia w aplikacji jest dla `knip --production` nieużywanym plikiem. Z magazynem sesji i wtyczką `deadcode` i `deps` są zielone. Biblioteki Testing Library, których nic nie importuje, `deps` zgłasza jako zbędne.
- P-35. Skan bezpieczeństwa zgłasza odczyt `mapa[zmienna]`. Szkic `useForm` z błędami pól w `Map` przechodzi typy, lint i skan. Schematy z D-9 dają jako pierwszy błąd kolejno: puste, zła długość, zły format, a wartości graniczne i hasło z 4 emoji traktują tak samo jak backend.
- P-36. Użytkownik wylogowuje się w trakcie ładowania, a spóźniona odpowiedź przychodzi przed zalogowaniem albo po zalogowaniu drugiej osoby. Zapis do magazynu w funkcji, która pobiera dane, zostawia w nim dane pierwszej osoby. Zapis przez `watch` w layoucie nie, bo znika razem z layoutem. Test był czerwony dla pierwszego wariantu i zielony dla drugiego.

## Miejsce poprawki

nie dotyczy: nowa funkcjonalność

## Decyzje

### Moje odpowiedzi z 2026-12-15

- D-1. Magazyn sesji i wtyczka `app/plugins/api.ts` są w pierwszym etapie, razem z klientem HTTP (P-34). `PRD.md` W-18 jest poprawiony. `SHAPE.md`, Przebieg implementacji, zostaje bez zmian, bo opisuje stan z zamkniętego wywiadu.
- D-2. Przebieg formularza trzyma `app/composables/useForm.ts`, a wygląd pola `app/components/FormField.vue` i `PasswordField.vue`. Strona ma schemat, pola i to, co robi po sukcesie.

### Decyzje agenta

Kontrakt, token i dane użytkownika:

- D-3. Magazyn sesji ma stan `token`, `user`, `notice` i `registeredEmail` oraz akcje `start(token)`, `end(reason?)`, `setUser(user)` i `finishRegistration(email)`. Powód to `"expired"` albo `"inactive"`. Użytkownika zapisuje wyłącznie `watch` w `app/layouts/default.vue` (P-36). [agent, C:100, kategoria: token i sesja użytkownika]
- D-4. `useForm` pokazuje komunikat z `getApiErrorMessage` przy każdym błędzie, a błąd inny niż `ApiError` rzuca dalej. To błąd w kodzie, więc ma być w konsoli (`standard_logging.md`, Frontend), a użytkownik nie może zostać bez reakcji. Dla takiego błędu `getApiErrorMessage` zwraca tekst o nieprzewidzianym błędzie z SN rozdz. 13, ten sam, który pokazuje `error.vue`. [agent, C:100]
- D-5. Wygasły token powstaje naprawdę: plik compose z katalogu tymczasowego nadpisuje `AUTH__TOKEN_LIFETIME_MIN` na 1 dla usługi `backend`, a agent czeka, aż token wygaśnie. Konto wyłącza w bazie `UPDATE` przez Pythona w kontenerze backendu. Pliki projektu i pack FastAPI zostają bez zmian (F-8). [agent, C:100]

Kod:

- D-6. Tytuły: `app.head` w `nuxt.config.ts` ma szablon z P-30 i `lang="pl"`, a strona ustawia `useHead({ title })`. Nieprzewidziany błąd ma tytuł `Aplikacja` i nie ma linku, bo jego tekst każe odświeżyć stronę. [agent, C:100]
- D-7. Wybór po kluczu z danych robi `Map` albo `switch`, a nie `obiekt[zmienna]`. Skan nie potrzebuje wtedy wyjątków (P-35). [agent, C:100]
- D-8. `useForm` pomija wysłanie, gdy poprzednie jeszcze trwa. Sama blokada przycisku nie chroni przed drugim Enterem, zanim Vue odświeży stronę. [agent, C:100]
- D-9. Schemat emaila to `z.string()` z `min` i `max`, a po nim `pipe(z.email())`. Puste `username` schemat zamienia na `undefined`, więc pole nie trafia do żądania (P-35). [agent, C:100, kategoria: walidacja po obu stronach]
- D-10. Pola mają `autocomplete`: `email`, `username`, `current-password` na logowaniu i `new-password` na rejestracji. Błąd jest połączony z polem przez `aria-describedby`. [agent, C:100]
- D-11. `package.json` nie ma sekcji `scripts` ani `postinstall`. Komendy stoją w makefile, tak jak w packu FastAPI, a `postinstall` uruchamiałby Nuxta przy `npm ci` w obrazie, zanim trafi tam kod aplikacji. [agent, C:100]
- D-12. Paczka wchodzi do `package.json` w etapie, który jej używa. Testing Library dochodzi więc w drugim (P-34). [agent, C:100]
- D-13. `.vscode/` poleca rozszerzenia Vue, ESLint, Prettier i Tailwind CSS, formatuje Prettierem przy zapisie i poprawia kod ESLintem tak, jak pack FastAPI robi to ruffem. [agent, C:100]

Testy:

- D-14. Testy stron renderują `app.vue` z podanym adresem, więc przechodzą przez strażników, layout i wtyczkę. Wspólny start i sprzątanie (magazyn, `sessionStorage`, dane Nuxta, `fetch`) jest w `test/fixtures/renderApp.ts`. `error.vue` test renderuje osobno, bo nie należy do `app.vue` (F-16). [agent, C:100]
- D-15. Klienta HTTP sprawdza w `test/unit/` lokalny serwer `node:http`, bo tylko tak widać zerwane połączenie, limit czasu i liczbę wysłanych żądań. [agent, C:100]
- D-16. Hasło z emoji stoi w teście jako `\u{1F600}`, więc komenda szukająca znaków zakazanych zostaje czysta. [agent, C:100]
- D-17. Przy K-8 dopuszczalne wpisy w konsoli to nieudane żądania, które dopisuje przeglądarka, i `NUXT_E1005` z Nuxta (P-31). Wpis z kodu packa jest błędem. [agent, C:100]

Kontener, dokumentacja i przebieg:

- D-18. Healthcheck ma te same czasy co w packu FastAPI: `interval` 10s, `timeout` 3s, `retries` 3, `start_period` 15s, `start_interval` 1s. Źródło: `contributions/docker-compose.yml:28` w packu FastAPI. [agent, C:100, kategoria: format template packa]
- D-19. Deweloperski `docker-compose.yml` ma w pierwszym etapie tylko `frontend-test`. Usługa `frontend` dochodzi w trzecim, razem z etapem `runtime` obrazu. [agent, C:100]
- D-20. README nie opisują pracy po sklonowaniu projektu, inaczej niż README backendu FastAPI, bo W-16 ogranicza je do lokalnego uruchomienia i rozwijania. [agent, C:100]
- D-21. Projekty nazywają się `nuxt-pack-porty` i `nuxt-pack-domyslny`. Ich konfiguracje leżą w katalogu tymczasowym. Po poprawce w packu projekt powstaje od nowa z `--force`, po wcześniejszym `docker compose down`, bo generator wymaga wolnych portów (F-4). [agent, C:100]
- D-22. Wiedza z implementacji trafia do SN, a `agent_docs/memory/` nie dostaje wpisu, bo K-14 nie pozwala zmieniać nic poza packiem i inicjatywą. [agent, C:100]

Nowych odstępstw od standardów nie ma. `app/composables/`, `app/components/` i `tsconfig.json` są w konwencji Nuxta, a pozostałe odstępstwa wymienia SN rozdz. 3.

## Zakres zmian

Ścieżki bez początku są względem `template_packs/frontend_nuxt/template/frontend/`. `manifest.yaml`, `.env.example` i `.env.local.example` zostają bez zmian. Każdy test jest raz czerwony: przed kodem albo po jego chwilowym zepsuciu.

### Etap 1. Szkielet, klient HTTP i sesja

Krok 1. Stan bazowy. Wyjście: pierwszy wpis w `REVIEW.md` z `git status --short`, wynikiem testów generatora, wersjami z F-12 i `npm audit`. Nowsza wersja albo podatność wraca do mnie (SN rozdz. 5).

Krok 2. Szkielet i narzędzia. Wejście: SN rozdz. 5-8 i 14.

| Plik                                                            | Co w nim jest                                                                         |
| --------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| `package.json`, `package-lock.json`                             | wersje z SN rozdz. 5 bez Testing Library, `overrides`, `engines`, `type: module`      |
| `nuxt.config.ts`                                                | `ssr: false`, moduły, CSS, `runtimeConfig`, `app.head` (D-6), typy testów, Tailwind   |
| `tsconfig.json`                                                 | odwołania do plików z `.nuxt/` (P-32)                                                 |
| `vitest.config.ts`                                              | projekty `unit` i `nuxt`                                                              |
| `eslint.config.mjs`, `eslint.security.config.mjs`               | SN rozdz. 6, Linter i Skan bezpieczeństwa                                             |
| `knip.json`, `.prettierrc`                                      | SN rozdz. 6, Formatowanie i Knip                                                      |
| `.gitignore`, `.gitattributes`, `.dockerignore`                 | SN rozdz. 6 i 16                                                                      |
| `.vscode/extensions.json`, `.vscode/settings.json`              | D-13                                                                                  |
| `makefile`                                                      | cele z SN rozdz. 6 oraz `check` i `full-check`, bez `test-integration` i `happy-path` |
| `app/app.vue`, `app/pages/index.vue`, `app/assets/css/main.css` | `NuxtPage`, nagłówek Twoje konto i import Tailwinda                                   |

Krok 3. Klient HTTP i sesja. Wejście: SN rozdz. 9 i 10.

- `app/types/user.ts`: `User` z `2-specyfikacja.md` rozdz. 10.1 i `AccessToken` z rozdz. 10.6.
- `app/utils/apiClient.ts`: `createApiClient`, `ApiError` i `SessionEndReason`.
- `app/utils/apiErrorMessage.ts`: na razie tylko stała z komunikatem o nieaktywnym koncie, z której korzysta magazyn.
- `app/stores/session.ts`: D-3. Tylko ten plik dotyka `sessionStorage`.
- `app/plugins/api.ts`: podaje `$api`, a odrzuconą sesję kończy i otwiera `/login` z adresem powrotu. Gdy tokena już nie ma, nic nie robi.

Krok 4. Testy.

- `test/fixtures/apiResponses.ts`: `createJsonResponse` i funkcje z odpowiedziami z kontraktu.
- `test/unit/apiClient.test.ts`: trzy rodzaje błędów, limit czasu, jedno wysłane żądanie, nagłówek `Authorization` tylko z tokenem, 401 z tokenem i bez niego, 403 `Inactive user` i inne 403, 500 bez końca sesji.
- `test/nuxt/session.test.ts`: token przeżywa utworzenie magazynu od nowa, `end` czyści token i użytkownika razem i ustawia komunikat według powodu, a `start` czyści komunikat i email. Przekierowania z wtyczki sprawdza dopiero krok 9, bo `/login` powstaje w drugim etapie.

Krok 5. Testy w kontenerze. `Dockerfile` z etapami `dependencies` i `test` oraz `docker-compose.yml` z usługą `frontend-test` (D-19). Wyjście: `make full-check COMPOSE="docker compose"` zielone.

Przystanek 1. Wpis w `REVIEW.md`, a agent czeka na moje uwagi.

### Etap 2. Ekrany, ochrona stron i formularze

Krok 6. Reguły bez ekranów. Wejście: SN rozdz. 11-13.

- `app/utils/apiErrorMessage.ts`: `getApiErrorMessage` i teksty, wybór po `detail`.
- `app/utils/redirectPath.ts`: `getRedirectPath`.
- `app/schemas/auth.ts`: `loginSchema` i `registerSchema` (D-9).
- `test/unit/apiErrorMessage.test.ts`: każdy `detail` z kontraktu, nieznany `detail`, błąd serwera, brak odpowiedzi, `ApiError` w polu `cause` innego błędu, błąd spoza klienta.
- `test/unit/redirectPath.test.ts`: ścieżka z parametrami i kotwicą, `//example.com`, `/\example.com`, pełny adres, `javascript:`, brak wartości i lista wartości.
- `test/unit/auth.test.ts`: te same wartości graniczne co `tests/unit/test_schemas.py` w packu FastAPI, hasło z 4 emoji i puste `username`.

Krok 7. Formularze.

- `app/composables/useForm.ts`: `useForm(schema, send)` zwraca `fieldErrors`, `formError`, `isSubmitting`, `submit(values)` i `clearFieldError(field)`.
- `app/components/FormField.vue`: etykieta, pole, błąd i miejsce na przycisk obok pola.
- `app/components/PasswordField.vue`: `FormField` z przyciskiem Pokaż i Ukryj.

Krok 8. Strony. Wejście: teksty z `SHAPE.md`, Ekrany.

- `app/app.vue`: dochodzi `NuxtLayout`.
- `app/middleware/authenticated.ts` i `guest.ts`: SN rozdz. 11.
- `app/layouts/public.vue`: wąska karta na jasnoszarym tle.
- `app/layouts/default.vue`: pasek z nazwą aplikacji i wylogowaniem, zawsze widoczny. Pod nim ładowanie, błąd z ponowną próbą albo strona.
- `app/pages/login.vue`, `register.vue` i `index.vue`: formularze, linki bez adresu powrotu i dane konta.
- `app/error.vue`: 404 z linkiem i nieprzewidziany błąd (D-6).

Krok 9. Testy stron. Testing Library wchodzi do `package.json` (D-12), a `test/fixtures/renderApp.ts` powstaje według D-14.

| Plik w `test/nuxt/`  | Co sprawdza                                                                                      |
| -------------------- | ------------------------------------------------------------------------------------------------ |
| `login.test.ts`      | sukces i powrót, obcy adres powrotu, złe dane, konto nieaktywne, 400, 500, brak odpowiedzi       |
| `register.test.ts`   | sukces z emailem na logowaniu, 409, błędy pól, żądanie bez pustego `username`, podwójne wysłanie |
| `account.test.ts`    | dane z nazwą i bez niej, ładowanie, błąd i ponowna próba z tokenem na miejscu                    |
| `sessionEnd.test.ts` | wejście bez tokena, 401 i 403 z komunikatem i powrotem, dwa 401 na raz, zalogowany na `/login`   |
| `logout.test.ts`     | wylogowanie przy danych, ładowaniu i błędzie, spóźniona odpowiedź z P-36                         |
| `password.test.ts`   | Pokaż i Ukryj na obu stronach                                                                    |
| `links.test.ts`      | logowanie z adresem powrotu, rejestracja i logowanie kończą się na `/`                           |
| `error.test.ts`      | 404 z linkiem i tytułem, nieprzewidziany błąd bez treści wyjątku                                 |

Krok 10. `standard_nuxt.md`, zmiany reguł z tego etapu:

- rozdz. 6: `tsconfig.json` i reguła z D-7,
- rozdz. 7: `composables/` w drzewie, a w tabeli decyzji przebieg formularza, wygląd pola, tytuł strony i przycisk wylogowania w layoucie,
- rozdz. 10: wylogowanie w pasku i powód, dla którego użytkownika zapisuje `watch`,
- rozdz. 11: linki bez adresu powrotu, tytuły, teksty ekranów i zachowanie `error.vue`,
- rozdz. 12: `useForm`, komponenty pól i przycisk przy haśle,
- rozdz. 17: tytuł w przykładzie `notes` i `useForm` przy formularzu,
- rozdz. 18 i 19: P-30 do P-36 ze wskazaniem tego planu oraz pozycja o wylogowaniu w checkliście.

Przystanek 2. `make full-check COMPOSE="docker compose"` zielone. Agent uruchamia `nuxt dev` z adresem API w zmiennej procesu i pokazuje mi zrzuty `/login`, `/register`, błędów pól, braku połączenia i 404.

### Etap 3. Obraz, contributions, README i wygenerowane projekty

Krok 11. `Dockerfile` dostaje etapy `build` i `runtime` (SN rozdz. 16), a deweloperski `docker-compose.yml` usługę `frontend` na `127.0.0.1:3000`.

Krok 12. Contributions.

- `contributions/docker-compose.yml`: `frontend` z `target: runtime` i healthcheckiem (D-18) oraz `frontend-test` z profilem `test`, `BACKEND_URL`, `FRONTEND_URL` i oboma portami z głównego `.env`.
- `contributions/README.md`: od `## Frontend - Nuxt`, w układzie packa FastAPI: opis, struktura katalogu, rozszerzanie i komendy developerskie.

Krok 13. `README.md` części: Co to jest, Stack, Uruchomienie z szybkim sprawdzeniem, Struktura, Rozszerzanie na przykładzie `notes`, Zasady kodu, Konfiguracja, Testy i komendy developerskie. Zasady kodu wypisują reguły z SN wprost, bo SN nie trafia do projektu.

Krok 14. Testy na działającym projekcie. `vitest.config.ts` dostaje projekty `integration` i `happy-path`, a makefile cele `test-integration` i `happy-path`.

- `test/integration/apiClient.test.ts`: rejestracja z nazwą i bez niej, 409, 400, logowanie, 401 bez tokena, dane użytkownika i nieważny token, który kończy sesję.
- `test/happy-path/happyPath.test.ts`: trzy kroki z SN rozdz. 15.

Krok 15. Projekt `nuxt-pack-porty`, porty 3100 i 18000. Agent najpierw sprawdza, czy F-5 jest już nieaktualne. Jeśli nie, pyta mnie przed generacją. Potem:

1. `python main.py <plik>`, `docker compose up -d --build` i stan usług.
2. `make test` w obu częściach, `make test-integration`, `make happy-path` dwa razy.
3. `make full-check` we frontendzie i `make run` przy zatrzymanym kontenerze frontendu.
4. Lista plików `frontend/` i tokeny z K-10.
5. Przejście w przeglądarce z tabeli niżej, razem z konsolą.
6. Pozostałe komendy z obu README, a `docker compose down` i ponowny start na końcu.

| Przejście w przeglądarce        | Oczekiwany wynik                                           |
| ------------------------------- | ---------------------------------------------------------- |
| scenariusz 1 z `SHAPE.md`       | dane na `/`, bez przeładowania strony                      |
| scenariusz 3, wyłączony backend | brak połączenia, ponowna próba i wylogowanie działają      |
| wygasły token (D-5)             | logowanie z komunikatem i powrót na stronę                 |
| wyłączone konto (D-5)           | komunikat o nieaktywnym koncie, z tokenem i przy logowaniu |
| nieznany adres                  | 404, a link prowadzi na `/`                                |
| `?redirect=//example.com`       | po zalogowaniu `/`                                         |

Krok 16. Kontener (K-9): start obrazu bez zmiennej, użytkownik procesu i adres wystawionego portu.

Krok 17. Projekt `nuxt-pack-domyslny`, konfiguracja bez sekcji `ports`: start, `make test-integration`, `make happy-path` i `docker compose down`.

Krok 18. Test rozszerzalności. Kopia katalogu części w katalogu tymczasowym, strona `/notes` według samego README, `git diff --no-index` z oryginałem i `make full-check COMPOSE="docker compose"`.

Krok 19. `standard_nuxt.md`: poprawki z trzeciego etapu, porównanie z kodem rozdział po rozdziale i checklista z rozdz. 19.

Przystanek 3. `nuxt-pack-porty` zostaje uruchomiony, żebym go przeklikał.

### Zamknięcie

Krok 20. `thesis-dod-review` w sesji, potem `thesis-dod-reviewer` trzy razy: kod aplikacji, testy, kontener z dokumentacją. Wyniki i poprawki trafiają do `REVIEW.md`.

Krok 21. Sprzątanie: `docker compose --profile test down -v --rmi local` w obu projektach, w packu i w kopii z kroku 18. Katalogi `node_modules`, `.nuxt` i `.output` znikają z packa.

## Kolejność wdrożenia

1. Kroki 1-5, przystanek 1.
2. Kroki 6-10, przystanek 2.
3. Kroki 11-19, przystanek 3.
4. Kroki 20 i 21, `PROMPTS.md` i zamknięcie.

Kroki dla mnie:

- przejrzeć zmiany i zrobić commit po każdym przystanku,
- przed krokiem 15 dopisać `make test-integration` w `generator/settings/readme.py`, tekstem z punktu 10 w `AUTHOR_CHANGES.md` poprzedniej inicjatywy,
- mieć włączony Docker Desktop i wolne porty 3000, 3100, 8000 i 18000,
- przeklikać `nuxt-pack-porty`,
- usunąć katalogi obu projektów z `C:\wju\MyProjects`.

## Definition of Done

- K-1. `make install`, a potem `make full-check COMPOSE="docker compose"` w katalogu części kończy się kodem 0 na każdym przystanku.
- K-2. Każdy wiersz tabeli z SN rozdz. 10 ma test z kroku 9, który sprawdza ekran i `sessionStorage`. Przyporządkowanie jest w `REVIEW.md`.
- K-3. `logout.test.ts` zielony, a po wstawieniu zapisu użytkownika w funkcji pobierającej dane czerwony.
- K-4. `auth.test.ts`, `apiErrorMessage.test.ts` i testy stron. Lista 15 komunikatów z SN rozdz. 13 i testów, które je wywołują, jest w `REVIEW.md`.
- K-5. `password.test.ts` i `links.test.ts` zielone.
- K-6. Krok 15, punkty 1 i 2. `docker compose ps -a` pokazuje `frontend` i `backend` jako healthy, a `migrate` jako `Exited (0)`. Po `docker compose down` lista usług jest pusta.
- K-7. Krok 17, wszystkie komendy z kodem 0.
- K-8. Tabela z kroku 15 z wynikiem każdego przejścia w `REVIEW.md`, a w konsoli tylko wpisy z D-17.
- K-9. `docker run --rm nuxt-pack-porty-frontend` kończy się kodem 1 i nazywa `NUXT_PUBLIC_API_BASE_URL`. `docker compose exec frontend id -un` daje `node`, a `docker compose port frontend 3000` daje `127.0.0.1:3100`.
- K-10. Lista plików `frontend/` w projekcie równa się liście z packa bez `docker-compose.yml`, powiększonej o `.env` i `.env.local`. W `.env.local.example` nie ma `{{`, a `docker compose config frontend` pokazuje adres z portem 18000.
- K-11. `git diff --no-index --stat` z kroku 18 pokazuje wyłącznie nowe pliki, a `make full-check` w kopii przechodzi.
- K-12. Lista komend z obu README z wynikiem każdej w `REVIEW.md`. README projektu ma punkty z KA-OUT-03 i komendy z KA-TEST-05.
- K-13. Krok 19 bez otwartych rozbieżności. README części sprawdza `make lint`, a resztę markdownu i znaki zakazane dwie komendy z katalogu głównego. Pierwsza przechodzi, a druga niczego nie wypisuje:

```text
npx --no-install prettier --check --ignore-path .gitignore template_packs/frontend_nuxt/standard_nuxt.md template_packs/frontend_nuxt/contributions/README.md
```

```text
git grep -nIP --untracked "[\x{2010}-\x{2027}\x{2190}-\x{21FF}\x{2212}\x{2215}\x{00D7}\x{00B7}\x{02BC}\x{037E}\x{0400}-\x{04FF}\x{2600}-\x{27BF}\x{1F300}-\x{1FAFF}]" -- template_packs/frontend_nuxt plans_finished/nuxt_template_pack_base
```

- K-14. `venv/Scripts/python -m pytest` przechodzi, a `git status --short` różni się od stanu z kroku 1 tylko plikami packa, inicjatywy i moimi własnymi zmianami.
- K-15. `REVIEW.md` ma trzy wpisy z przystanków i wyniki review z kroku 20, bez otwartych blokerów.

## Ryzyka

- Zmieniam generator w tym samym czasie. Gdy przestanie generować, agent opisuje, co zobaczył, i czeka.
- `docker compose config` bez nazwy usługi wypisuje `AUTH__SECRET_KEY` backendu. Agent podaje zawsze usługę `frontend`.
- Testy stron działają na `happy-dom`, więc nie pokażą, że zbudowana strona nie wstaje w przeglądarce. Pokaże to dopiero krok 15.
- Między krokiem 1 a przystankiem 3 może wyjść nowa podatność. `make audit` będzie wtedy czerwony bez żadnej zmiany w packu, a decyzja należy do mnie.
- Po ponownym wygenerowaniu projektu wolumen z bazą zostaje, a klucz tokenów jest nowy. Wcześniejsze logowania w przeglądarce kończą się wtedy komunikatem o wygasłej sesji i nie jest to błąd.
- Prettier uruchomiony z katalogu głównego na README części użyłby `.prettierrc` packa z wtyczką Tailwinda i bez `node_modules` skończyłby się błędem. Dlatego K-13 sprawdza ten plik przez `make lint`.

## Otwarte pytania

Brak.

## Pliki uzupełniające

Brak.
