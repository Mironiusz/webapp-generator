# Review: implementacja template packa Nuxta

## 2026-12-15, krok 1: stan bazowy

Wywołaniem `thesis-plan-implement` zaakceptowałem `PLAN.md`. Plan jest kompletny: nie ma otwartych pytań, a `SHAPE.md` nie ma pytania blokującego.

- Pliki cytowane w planie zgadzają się z faktami. F-5 nadal obowiązuje: w `README_OUTRO` nie ma `make test-integration`, a potrzebuje tego dopiero krok 15.
- Testy generatora przechodzą.
- Wersje 25 paczek są takie jak w F-12, nowszych nie ma. `npm audit` na zestawie z `package.json` zgłasza 0 podatności.
- Docker nie ma kontenerów, obrazów ani wolumenów, a porty 3000, 3100, 8000 i 18000 są wolne.

`git status --short` przed zmianami, do porównania w K-14:

```text
 M BACKLOG.md
 M docs/phase-1-docs/4-architektura.md
 M generator/cli/arguments.py
 M generator/configuration/schema.py
 M generator/configuration/validation.py
 M generator/core/core.py
 M generator/settings/config.py
 M pyproject.toml
 M tests/cli/test_arguments.py
 M tests/core/test_core.py
?? generator/cli/wizard.py
?? plans/
?? test1.yaml
?? tests/cli/conftest.py
?? tests/cli/helpers.py
?? tests/cli/test_wizard.py
```

## 2026-12-15, kroki 2-5: czego plan nie przewidział

Numeracja sprawdzeń idzie dalej po P-36 z planu. Środowisko: Windows 11, Node.js 24.18.0, npm 12.2.0, a w kontenerze `node:26-trixie-slim`.

| Sprawdzenie | Co było uruchomione                                            | Wynik                                                                   |
| ----------- | -------------------------------------------------------------- | ----------------------------------------------------------------------- |
| P-37        | `ofetch` 1.5.1 z serwerem, który zrywa albo wstrzymuje body    | opcja `timeout` nie działa po nagłówkach, zerwanie daje `TypeError`     |
| P-38        | `eslint --fix` na funkcji bez docstringa                       | wstawia pusty docstring i kończy się kodem 0                            |
| P-39        | `knip --production` ze wspólnym plikiem testów                 | zgłasza go jako nieużywany, a po zmianie wzorca nadal łapie martwy kod  |
| P-40        | `nuxt prepare`, `eslint` i `knip` po usunięciu `.nuxtrc`       | plik tworzy dopiero `knip`, bo wczytuje `vitest.config.ts`              |
| P-41        | pełny adres i `//example.com/x` podane klientowi               | pierwszy odrzuca `typecheck`, drugi trafia do API, a nie na obcy serwer |
| P-42        | celowe błędy w kodzie, w teście i pusty wybór testów           | każde narzędzie i `make test` kończą się błędem                         |
| P-43        | 401 na żądanie pierwszej osoby po zalogowaniu drugiej w karcie | druga osoba traci sesję                                                 |

Decyzje agenta:

- Limit 10 sekund ustawia `AbortSignal.timeout`, a nie opcja `timeout`, i obejmuje też czytanie body. Każdy błąd bez odpowiedzi klient zamienia na `no-response`. Bez tego strona mogłaby zostać w ładowaniu na zawsze, czego zakazuje `standard_errors.md`. [agent, C:100]
- Ścieżka podawana klientowi ma typ, który wymaga ukośnika na początku, więc pełny adres zatrzymuje `make typecheck`. [agent, C:100]
- `.nuxtrc` należy do packa. Zapisuje go sam Nuxt, więc i tak pojawiałby się w projekcie po pierwszych testach. [agent, C:100]
- Reguła docstringów ma wyłączony autofix. To zaostrzenie konfiguracji. [agent, C:100]
- `knip.json` wyłącza `test/` ze skanu martwego kodu, zapisem z dokumentacji Knipa. Wymaga tego `standard_code_quality.md`, Martwy kod: skan obejmuje kod aplikacji bez testów. [agent, C:100]
- `compatibilityDate` w `nuxt.config.ts` ma datę tego etapu, bo Nuxt nie ma wartości domyślnej. [agent, C:100]

Odstępstwo od kroku 3: typ `AccessToken` i słowo `export` przy `ApiError` wejdą w drugim etapie, razem z kodem, który ich używa. Teraz `make deadcode` zgłaszałby je jako martwe, a K-1 wymaga zielonego przebiegu na każdym przystanku. Poluzowania Knipa z tego powodu nie ma.

`standard_nuxt.md` ma poprawione rozdziały 6, 9 i 18 tam, gdzie kod z tego etapu zmienił regułę. Pozostałe zmiany z kroku 10 zostają w drugim etapie.

## 2026-12-15, przystanek 1

K-1: `make install` od zera, a potem `make full-check COMPOSE="docker compose"` kończą się kodem 0. W kontenerze przechodzą 33 testy, jako użytkownik `node`.

Każdy z 33 testów był choć raz czerwony, po jednym z 27 celowych zepsuć kodu. Kod po próbach jest bez zmian, co potwierdza suma kontrolna plików.

Szkielet agent otworzył też w przeglądarce, przez `nuxt dev`: tytuł to Twoje konto - Aplikacja, styl Tailwinda działa, a żądanie przy wyłączonym backendzie kończy się błędem `no-response` i zostawia token.

K-14 na ten moment: testy generatora przechodzą, a od stanu bazowego doszły tylko pliki packa i ten dziennik.

Do mojej decyzji:

- P-43. Pierwsza osoba z wygasłym tokenem wylogowuje się, zanim przyjdzie odpowiedź, a druga loguje się w tej samej karcie. Spóźnione 401 pierwszej kończy wtedy sesję drugiej, z komunikatem o wygasłej sesji. Wtyczka sprawdza zgodnie z planem tylko to, czy jakiś token jest. Wystarczy, żeby klient zgłaszał koniec sesji tylko wtedy, gdy odrzucony token jest nadal tym bieżącym. Sytuacja jest rzadka i nie ujawnia danych. Agent kodu nie zmienił, bo token i sesja to kategoria ryzyka blokującego.

Do wiadomości:

- npm 12 przy instalacji ostrzega, że nie uruchomił skryptu `postinstall` paczki `esbuild`. Wszystkie komendy z tego etapu działają bez niego, build aplikacji sprawdzi trzeci etap.
- `make run` nie był uruchomiony z plikami środowiskowymi, bo potrzebuje projektu z kroku 15. Bez nich zatrzymuje się przed startem, zgodnie z regułą.

## 2026-12-18, decyzja P-43

Decyzja użytkownika z 2026-12-18: poprawka wchodzi przed drugim etapem.

Klient wywołuje `onSessionEnd` tylko wtedy, gdy token z żądania jest nadal tym, który zwraca `getToken()`. Warunek z wtyczki, która nic nie robiła bez tokena, przeszedł do klienta, bo nowy warunek go obejmuje: po wylogowaniu bieżącym tokenem jest `null`. Dwa 401 na raz dalej kończą sesję raz, bo wtyczka czyści token, zanim klient obsłuży drugą odpowiedź. Sprawdzi to `sessionEnd.test.ts` z kroku 9.

Nowe testy w `test/unit/apiClient.test.ts`: odrzucenie starego tokena po wylogowaniu, po zalogowaniu innej osoby i 403 `Inactive user` po zalogowaniu innej osoby. Przed poprawką wszystkie trzy były czerwone, po niej przechodzi 36 testów. `standard_nuxt.md` ma poprawioną regułę w rozdz. 10 i źródło w rozdz. 18.

## 2026-12-18, kroki 6-10

Powstały reguły bez ekranów (`apiErrorMessage.ts`, `redirectPath.ts`, `schemas/auth.ts`), przebieg formularza i pola (`useForm.ts`, `FormField.vue`, `PasswordField.vue`), strony, strażnicy, layouty i `error.vue`. Testing Library weszła do `package.json` w wersjach z SN rozdz. 5, `npm audit` zgłasza 0 podatności, a `@testing-library/dom` jest w jednej wersji. Typ `AccessToken` i `export` przy `ApiError` weszły razem z kodem, który ich używa, zgodnie z odstępstwem z etapu 1.

Nowe ustalenie:

| Sprawdzenie | Co zrobione                             | Wynik                                                                                                                                      |
| ----------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| P-44        | kliknięcie w `NuxtLink` w teście strony | strona się nie zmienia: zaślepka `RouterLink` z `@nuxt/test-utils` 4.5.0 woła `preventDefault`, a vue-router 5 pomija anulowane kliknięcie |

Decyzje agenta:

- `Not authenticated` nie ma własnego tekstu w `getApiErrorMessage` i dostaje tekst o błędzie serwera, tak jak nieznane `detail`. Na żądanie z bieżącym tokenem kończy sesję, a komunikat pokazuje logowanie. Na stronie mogłaby go pokazać tylko odpowiedź po zmianie sesji, a wtedy strony, która ją wysłała, już nie ma. [agent, C:100]
- Komunikat z magazynu sesji znika na `/login` przy pierwszym wysłaniu formularza, a poprzedni błąd na czas kolejnej próby. Bez tego przy próbie bez odpowiedzi backendu przez 10 sekund wisiałby komunikat Konto zostało utworzone albo stary błąd. SN rozdz. 10 mówi, że komunikat stoi do wysłania formularza. [agent, C:100]
- `getRedirectPath` używa `URL.parse`, który przy złym adresie zwraca `null` zamiast rzucać wyjątek, i oddaje ścieżkę po rozwinięciu adresu. Dzięki temu `/` z tabulatorem i `//example.com` za nim też kończy się na `/`. [agent, C:100]
- `error.vue` czyta pole `status`, bo `statusCode` jest w Nuxcie 4.7.1 oznaczone jako przestarzałe. [agent, C:100]
- Ścieżki endpointów z kontraktu stoją w `test/fixtures/apiResponses.ts`, wspólne dla testów jednostkowych i testów stron. [agent, C:100]
- Testy linków przechodzą pod adres linku przez router (`followLink`), bo kliknięcie w teście nie działa (P-44). Kliknięcie sprawdzi przejście w przeglądarce w kroku 15. [agent, C:100]

Testy ponad tabelę z kroku 9, bo zachowania z D-4 i SN rozdz. 10 nie miały w niej testu:

- `test/nuxt/useForm.test.ts`: błąd spoza klienta API daje tekst o nieprzewidzianym błędzie i trafia dalej (D-4),
- dwa testy komunikatu nad formularzem w `login.test.ts`,
- tytuł karty w `login.test.ts`, `register.test.ts` i `account.test.ts`.

Odstępstwo od tabeli kroku 9: dwa 401 na raz sprawdza test, w którym drugie 401 przychodzi już po przekierowaniu. Dwa 401 w tej samej chwili nie zostawiają śladu, bo oba widzą jeszcze ten sam adres strony, i taki test przechodził także po wyłączeniu poprawki P-43. SN rozdz. 10 opisuje właśnie przypadek po przekierowaniu.

`standard_nuxt.md` ma zmiany z kroku 10 w rozdz. 6, 7, 9-13, 15, 17, 18 i 19. Data w nagłówku zostaje 2026-12-15, bo od tego dnia wyszły nowsze wersje paczek, a zdanie o wersjach odwołuje się do tej daty (przystanek 2, Do mojej decyzji).

## 2026-12-18, przystanek 2

K-2, wiersze tabeli z SN rozdz. 10 i testy, które sprawdzają ekran i `sessionStorage`:

| Wiersz                                              | Test                                                                         | Ekran                                                  | Token                          |
| --------------------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------ | ------------------------------ |
| wejście na chronioną stronę bez tokena              | `sessionEnd.test.ts`, entering a page, bez tokena                            | `/login` z adresem powrotu, bez komunikatu i żądania   | brak                           |
| 401 na żądanie z tokenem                            | `sessionEnd.test.ts`, session rejected by the backend, an invalid token      | `/login` z komunikatem o wygasłej sesji                | znika                          |
| 403 `Inactive user` na żądanie z tokenem            | `sessionEnd.test.ts`, session rejected by the backend, a disabled account    | `/login` z komunikatem o nieaktywnym koncie            | znika                          |
| 500 albo brak odpowiedzi                            | `account.test.ts`, backend failure, oba przypadki                            | komunikat i Spróbuj ponownie na `/`                    | zostaje                        |
| złe dane, nieaktywne konto albo błąd przy logowaniu | `login.test.ts`, failed login, pięć przypadków                               | komunikat, wpisany email, aktywny przycisk             | brak                           |
| udana rejestracja                                   | `register.test.ts`, successful registration, pierwszy test                   | `/login` z komunikatem i wpisanym emailem              | brak                           |
| wylogowanie                                         | `logout.test.ts`, logging out, przy danych, w trakcie ładowania i po błędzie | `/login` bez komunikatu i bez danych poprzedniej osoby | znika, magazyn bez użytkownika |

K-3: `logout.test.ts` jest zielony. Po przeniesieniu `session.setUser` do funkcji, która pobiera użytkownika, czerwone są oba testy z grupy late response for the previous user, czyli odpowiedź poprzedniej osoby przed kolejnym zalogowaniem i po nim.

K-4, komunikaty z SN rozdz. 13 i testy, które je wywołują:

| Komunikat                | Testy                                                                                                 |
| ------------------------ | ----------------------------------------------------------------------------------------------------- |
| 401 przy logowaniu       | `apiErrorMessage.test.ts`, `login.test.ts` failed login                                               |
| 403                      | `apiErrorMessage.test.ts`, `login.test.ts` failed login, `sessionEnd.test.ts`                         |
| 409                      | `apiErrorMessage.test.ts`, `register.test.ts` failed registration                                     |
| 400 mimo sprawdzenia pól | `apiErrorMessage.test.ts`, `login.test.ts` failed login                                               |
| 500 i inne błędy         | `apiErrorMessage.test.ts` (500, nieznane `detail`, brak `detail`), `login.test.ts`, `account.test.ts` |
| brak odpowiedzi          | `apiErrorMessage.test.ts`, `login.test.ts`, `account.test.ts`                                         |
| wygasła sesja            | `session.test.ts`, `sessionEnd.test.ts`                                                               |
| po rejestracji           | `session.test.ts`, `register.test.ts` successful registration, `login.test.ts` message above the form |
| puste pole               | `auth.test.ts` (email, hasło), `register.test.ts` field errors                                        |
| zły format emaila        | `auth.test.ts` (trzy formaty), `register.test.ts` field errors                                        |
| za długi email           | `auth.test.ts` (255 znaków, także bez `@`), `register.test.ts` field errors                           |
| zła długość hasła        | `auth.test.ts` (7, 129, cztery emoji), `register.test.ts` field errors                                |
| zła długość nazwy        | `auth.test.ts` (2, 65), `register.test.ts` field errors                                               |
| strona 404               | `error.test.ts`                                                                                       |
| nieprzewidziany błąd     | `apiErrorMessage.test.ts` (błędy spoza klienta), `useForm.test.ts`, `error.test.ts`                   |

Każda reguła pola ma w `auth.test.ts` test po obu stronach granicy: email 254 i 255 znaków, hasło 7 i 8 oraz 128 i 129, nazwa 2 i 3 oraz 64 i 65. Pusta nazwa nie trafia do danych.

Nowsze wersje paczek z `npm view` na 2026-12-18, do mojej decyzji według SN rozdz. 5:

| Paczka        | W packu | Najnowsza |
| ------------- | ------- | --------- |
| `vue`         | 3.5.47  | 3.5.48    |
| `vue-router`  | 5.7.1   | 5.7.6     |
| `pinia`       | 4.1.0   | 4.1.1     |
| `@pinia/nuxt` | 1.0.3   | 1.0.4     |
| `vue-tsc`     | 3.4.1   | 3.4.3     |
| `knip`        | 6.56.0  | 6.56.2    |

TypeScript 7.1.2 i `@testing-library/dom` 10.4.2 zostają poza listą: pierwszy wyklucza reguła z SN rozdz. 5, a drugiego `@testing-library/vue` 8.1.0 nie przyjmuje, bo wymaga wersji 9. Reszta paczek jest w najnowszych wersjach.

Celowe zepsucia kodu, dwie rundy po 55 i 18 zmian w plikach z `app/`. Każdy test dopisany w tym etapie był choć raz czerwony. Zielone w obu rundach zostało 31 testów z etapu 1 (`apiClient.test.ts`, `session.test.ts`), których te rundy nie celowały, a które były czerwone w rundzie z przystanku 1. Kod po próbach jest bez zmian, co potwierdza suma kontrolna plików. Dwóch zmian nie wykrył żaden test, bo żadna nie zmienia zachowania:

- odwrócona kolejność komunikatu z magazynu i błędu formularza na `/login`, bo wysłanie formularza ukrywa komunikat z magazynu, zanim pojawi się błąd,
- drugie `session.end(reason)` na początku obsługi końca sesji, bo zakończenie sesji dwa razy daje ten sam stan.

Pierwsza runda pokazała, że test dwóch 401 w tej samej chwili był zielony także po wyłączeniu poprawki P-43. Test zmienił się na drugie 401 po przekierowaniu i w drugiej rundzie był czerwony razem z trzema testami klienta. Test wejścia bez tokena dostał sprawdzenie `sessionStorage`, którego wymaga K-2.

K-1: `make install`, a potem `make full-check COMPOSE="docker compose"` kończą się kodem 0. W kontenerze przechodzi 136 testów w 14 plikach, `npm audit` zgłasza 0 podatności, a po przebiegu nie zostaje żaden kontener. Testy ze środowiska `nuxt` wypisują informację Vue, że `<Suspense>` jest eksperymentalny. Pochodzi ze środowiska testowego Nuxta, była też w etapie 1 i nie jest błędem.

`nuxt dev` z `NUXT_PUBLIC_API_BASE_URL=http://localhost:18000`, na porcie 3105 i bez backendu. Zrzuty zrobił headless Edge przez protokół DevTools:

| Zrzut                                              | Tytuł karty                      | Wynik                                           |
| -------------------------------------------------- | -------------------------------- | ----------------------------------------------- |
| `/login`                                           | Logowanie - Aplikacja            | karta z polami, Pokaż i linkiem do rejestracji  |
| `/register`                                        | Rejestracja - Aplikacja          | trzy pola, Pokaż i link do logowania            |
| błędy pól (`bez-malpy`, `ab`, puste hasło)         | Rejestracja - Aplikacja          | trzy komunikaty z SN rozdz. 13 pod polami       |
| brak połączenia (poprawne dane, backend wyłączony) | Logowanie - Aplikacja            | komunikat nad formularzem, wpisane dane zostają |
| 404 (`/nie-ma-takiej-strony`)                      | Nie ma takiej strony - Aplikacja | nagłówek i link Wróć na stronę główną           |

Konsola przeglądarki ma wpisy Vite, informację o `<Suspense>`, odrzucone połączenie z backendem, `VUE_ROUTER_R0004` i `NUXT_E1005` dla nieznanego adresu. Wszystkie pochodzą z trybu dev, przeglądarki albo Nuxta, żaden z kodu packa.

Do mojej decyzji przed etapem 3: podniesienie paczek z tabeli wyżej.

## 2026-12-19, podniesienie paczek

Zgodziłem się na podniesienie sześciu paczek z tabeli w poprzednim wpisie: `vue` 3.5.48, `vue-router` 5.7.6, `pinia` 4.1.1, `@pinia/nuxt` 1.0.4, `vue-tsc` 3.4.3 i `knip` 6.56.2. W `package-lock.json` zmieniły się tylko one i ich własne zależności, `overrides` zostają bez zmian. `npm outdated` pokazuje już tylko TypeScript i `@testing-library/dom`, które zostają celowo. Kod w `app/` i testy się nie zmieniły.

Sprawdzenia powtórzone na nowych wersjach:

| Sprawdzenie      | Co zrobione                                                                 | Wynik                                                                        |
| ---------------- | --------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| K-1, P-1         | `make install`, potem `make full-check COMPOSE="docker compose"`            | kod 0, 136 testów w kontenerze, 0 podatności                                 |
| P-3              | błąd typu w szablonie `.vue`, w pliku `.ts` aplikacji i w testach obu grup  | `vue-tsc` zgłasza każdy                                                      |
| P-34             | nieużywana paczka, nieużywany eksport i nieużywany plik                     | Knip zgłasza każde                                                           |
| P-18, P-22, P-43 | zepsute porównanie originu, warunek bieżącego tokena i strażnik             | testy są czerwone przy każdym zepsuciu                                       |
| P-18, P-31       | headless Edge na `nuxt dev` i zaślepce backendu z odpowiedziami z kontraktu | linki, strażnicy, powrót, obcy adres, 401, wylogowanie i link z 404 działają |
| P-44             | kliknięcie w `NuxtLink` w teście strony                                     | strona nadal się nie zmienia, `followLink` zostaje                           |

Nowe ustalenie:

| Sprawdzenie | Co zrobione                               | Wynik                                                                                                                                                |
| ----------- | ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| P-45        | wejście z tokenem na `/` przez `nuxt dev` | konsola może dostać `NUXT_E4011`: wtyczka `check-if-page-unused` z Nuxta 4.7.1 nie widzi `NuxtPage`, gdy layout `default` pokazuje jeszcze ładowanie |

`NUXT_E4011` nie wynika z podniesienia paczek, bo `nuxt` zostaje w tej samej wersji, a Nuxt dodaje tę wtyczkę tylko w trybie dev. D-17 jej nie wymienia. K-8 sprawdza zbudowany projekt, więc tam nie powinna się pojawić, co potwierdzi krok 15.

Nie powtórzone, bo wymagają zbudowanej aplikacji albo testów z etapu 3: P-5 do P-8, P-15 i P-3 dla katalogów testów, których jeszcze nie ma. Wychodzą w krokach 11-19.

`standard_nuxt.md` ma nowe wersje w rozdz. 5, datę 2026-12-19 w nagłówku, zdanie o `NUXT_E4011` w rozdz. 11 i źródła w rozdz. 18.

## 2026-12-19, kroki 11-19

Powstały etapy `build` i `runtime` w `Dockerfile`, usługa `frontend` w deweloperskim `docker-compose.yml`, pełny wkład do `docker-compose.yml` i README projektu, README części, testy integracyjne i happy path z celami w makefile. Paczki się nie zmieniły, `npm audit` zgłasza 0 podatności.

F-5 było nadal aktualne, więc agent zapytał przed generacją. Odpowiedziałem, że wpiszę zmianę sam, a agent ma iść dalej. `README_OUTRO` ma już `make test-integration` i oba projekty w ostatecznej postaci powstały z tym tekstem.

Nowe ustalenia:

| Sprawdzenie | Co zrobione                                                | Wynik                                                                                         |
| ----------- | ---------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| P-46        | prawdziwe 500 z backendu FastAPI, w przeglądarce           | odpowiedź nie ma nagłówka CORS, więc klient zgłasza `no-response`, a nie `server`             |
| P-47        | zmiana adresu API i pliku z `env_file`                     | `docker compose up -d` daje nowy adres bez budowania, `docker compose restart` zostawia stary |
| P-48        | `make run` w projekcie, po zatrzymaniu kontenera frontendu | strona na porcie 3100, z adresem z `.env.local`, a backend wpuszcza ją przez CORS             |
| P-49        | celowe zepsucia klienta, schematu, portów i usług          | każdy z 13 nowych testów był czerwony, a frontend spóźniony o 8 sekund nie psuje happy path   |
| P-50        | obraz bez zmiennej, użytkownik, zatrzymanie                | kod 1 z nazwą zmiennej, `node`, zatrzymanie w 0,3 sekundy                                     |
| P-51        | strona `/notes` złożona wyłącznie z bloków kodu z README   | trzy nowe pliki, 139 testów zielonych, a testy z przykładu łapią trzy celowe zepsucia         |

Decyzje agenta:

- Funkcja `createClient` przeszła z `test/unit/apiClient.test.ts` do `test/fixtures/apiClient.ts`, bo używają jej trzy rodzaje testów. Same testy jednostkowe się nie zmieniły. [agent, C:100]
- Zmienne dla testów na działającym projekcie czyta tylko `test/fixtures/runningProject.ts`, schematem Zoda. Bez projektu test kończy się błędem z nazwą zmiennej, a skan bezpieczeństwa nie widzi `process.env[zmienna]`. [agent, C:100]
- Test integracyjny pustej nazwy bierze dane z `registerSchema`, więc sprawdza to, co naprawdę wysyła formularz. [agent, C:100]
- Happy path nie wymaga nagłówka `Access-Control-Allow-Methods`, bo przeglądarka nie potrzebuje go dla GET i POST. Wymaganie odrzuciłoby poprawny backend. [agent, C:100]
- Kod przykładu `notes` stoi tylko w README części, a `standard_nuxt.md` rozdz. 17 do niego odsyła. Dwa egzemplarze rozjechałyby się przy pierwszej zmianie. [agent, C:100]
- Test rozszerzalności (krok 18) był przed krokiem 15, bo nie potrzebuje projektu. README części zmieniło się potem tylko o dwa zdania w Zasadach kodu, bez bloków kodu. [agent, C:100]
- Usługę `frontend` z deweloperskiego `docker-compose.yml` agent uruchomił z nakładką, która zastępuje pliki środowiskowe zmienną, bo w packu tych plików nie ma, a agent ich nie tworzy. [agent, C:100]

`standard_nuxt.md` ma poprawki w rozdz. 6-9 i 15-18. Najważniejsza jest w rozdz. 8: po zmianie portu nie wystarcza restart kontenera, musi powstać od nowa (P-47).

## 2026-12-19, przystanek 3

K-1: `make install`, a potem `make full-check COMPOSE="docker compose"` w packu kończą się kodem 0, 136 testów.

K-6, `nuxt-pack-porty`, ostatnia generacja z `--force`:

| Komenda                                    | Wynik                                                                               |
| ------------------------------------------ | ----------------------------------------------------------------------------------- |
| `docker compose up -d --build`             | `frontend` i `backend` healthy, `migrate` w `Exited (0)`                            |
| `make test` we frontendzie i w backendzie  | 136 i 114 testów                                                                    |
| `make test-integration`                    | 8 testów                                                                            |
| `make happy-path` dwa razy pod rząd        | 5 testów, oba razy                                                                  |
| `docker compose down`, potem ponowny start | po zatrzymaniu zero kontenerów, po starcie obie usługi healthy i happy path zielony |

K-7, `nuxt-pack-domyslny` na portach 3000 i 8000: start, `make test-integration`, `make happy-path` i `docker compose down` kończą się kodem 0.

K-8, przejście zbudowanej aplikacji w przeglądarce na `nuxt-pack-porty`:

| Przejście                       | Wynik                                                                                                     |
| ------------------------------- | --------------------------------------------------------------------------------------------------------- |
| scenariusz 1                    | dane na `/`, bez przeładowania strony, po drodze błędy pustych pól, Pokaż i Ukryj i odrzucone złe hasło   |
| scenariusz 3, wyłączony backend | brak połączenia, token zostaje, ponowna próba po włączeniu pokazuje dane, wylogowanie działa bez backendu |
| wygasły token                   | logowanie z komunikatem, po zalogowaniu powrót na `/?zakladka=dane#email`                                 |
| wyłączone konto                 | Konto jest nieaktywne., z tokenem i przy logowaniu                                                        |
| nieznany adres                  | 404, kliknięty link prowadzi na `/`                                                                       |
| `?redirect=//example.com`       | po zalogowaniu `/`                                                                                        |

Konsola zbudowanej aplikacji ma tylko nieudane żądania dopisane przez przeglądarkę i `NUXT_E1005` (D-17). `NUXT_E4011` z P-45 się w niej nie pojawia. Kliknięcia w `NuxtLink`, których testy nie sprawdzają (P-44), działają. Przy szerokości 375 pikseli nic nie wystaje poza ekran.

K-9: `docker run --rm nuxt-pack-porty-frontend` kończy się kodem 1 i podaje `NUXT_PUBLIC_API_BASE_URL`, proces działa jako `node`, a port to `127.0.0.1:3100`.

K-10: pliki `frontend/` w projekcie to pliki packa bez `docker-compose.yml`, z `.env` i `.env.local`. W `.env.local.example` nie ma `{{`, a `docker compose config frontend` pokazuje adres z portem 18000.

K-11: `git diff --no-index --stat` z kroku 18 pokazuje trzy nowe pliki i nic więcej, a `make full-check` w kopii przechodzi.

K-12, komendy z README części i z wkładu do README projektu, uruchomione w `nuxt-pack-porty`:

| Komenda                                                                                             | Wynik                                       |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| `docker compose up -d --build`, `up -d frontend`, `ps`, `logs -f frontend`, `stop frontend`, `down` | działają                                    |
| `make install`, `prepare`, `lint`, `format`, `typecheck`, `deps`, `deadcode`, `security`, `audit`   | kod 0, `format` niczego nie zmienił         |
| `make check`, `make full-check`                                                                     | kod 0                                       |
| `make test`, `make test-integration`, `make happy-path`                                             | kod 0                                       |
| `make run`                                                                                          | strona na porcie 3100, adres z portem 18000 |

README projektu opisuje uruchomienie, strukturę, rozszerzanie obu części i komendy (KA-OUT-03), a zakończenie wszystkie cztery komendy testów (KA-TEST-05).

K-13: wersje, 15 komunikatów, ścieżki i cele makefile ze standardu zgadzają się z kodem. Prettier i komenda szukająca znaków zakazanych przechodzą.

K-14: testy generatora przechodzą. Poza packiem i tym katalogiem są tylko moje zmiany w `generator/settings/readme.py` i `generator/pipeline/pipeline.py`.

Do mojej decyzji, poza zakresem tej inicjatywy:

- P-46. Pack FastAPI wysyła błąd 500 bez nagłówka CORS, bo handler dla `Exception` (`app/api/errors.py:82`) działa na zewnątrz `CORSMiddleware` (`app/main.py:65`). Przeglądarka ukrywa taką odpowiedź, więc użytkownik widzi Brak połączenia z serwerem. zamiast Wystąpił błąd serwera. Kryteria nie testują odpowiedzi 500 i żadne K od tego nie zależy. Agent niczego w packu FastAPI nie zmienił. To pozycja do sekcji Odłożone w `BACKLOG.md`.

Otwarte: krok 20, czyli oba review (K-15), i krok 21, czyli sprzątanie. Zaczną się po moich uwagach do tego etapu. `nuxt-pack-porty` jest uruchomiony pod `http://localhost:3100`.

## 2026-12-19, krok 20: review końcowe

Uwag do etapu 3 nie miałem, kazałem zrobić review.

| Review                                                                 | Werdykt                   | Blokery |
| ---------------------------------------------------------------------- | ------------------------- | ------- |
| w sesji, cały pack z contributions, README części i `standard_nuxt.md` | `ready after minor fixes` | 0       |
| niezależne, kod aplikacji i konfiguracja narzędzi                      | `not ready`               | 1       |
| niezależne, testy                                                      | `ready after minor fixes` | 0       |
| niezależne, kontener i dokumentacja                                    | `ready after minor fixes` | 0       |

Niezależni recenzenci dostali kod po poprawkach z review w sesji. Werdykty dotyczą stanu sprzed poprawek, które opisuje reszta wpisu. Każde ustalenie o zachowaniu agent odtworzył sam, zanim coś zmienił.

Bloker: kto wylogował się w trakcie ładowania, mógł zostawić swoje dane następnej osobie w tej samej karcie. Layout działa jeszcze przez chwilę, zanim otworzy się `/login`, i zapisywał odpowiedź, która w tym czasie przyszła. Teraz `session.setUser()` bez tokena niczego nie zapisuje. Test K-3 tego nie łapał, bo wysyłał odpowiedź dopiero po otwarciu logowania.

Pozostałe poprawki w kodzie i w obrazie:

- `getRedirectPath` odrzuca ścieżkę, która po rozwinięciu zaczyna się od `//`. Przy `/login?redirect=/.//example.com` logowanie się udawało, a formularz pokazywał nieprzewidziany błąd. Na obcą stronę nie przechodził, bo zatrzymywał to Nuxt.
- Komunikat dla `/login` znika z magazynu przy wysłaniu formularza, przez `session.clearNotice()`. Wcześniej po nieudanym logowaniu, przejściu na rejestrację i powrocie Konto zostało utworzone pojawiało się drugi raz.
- Puste `detail` w błędzie daje komunikat o błędzie serwera, a nie pusty tekst.
- Pliki `.output/` w obrazie należą do roota. Wcześniej proces mógł nadpisać własny kod.
- Użytkownik nazywa się wszędzie `user`. Wcześniej był raz `user`, raz `account` (`standard_naming.md`).

Testy, których brakowało: dane poprzedniej osoby po własnym `getCachedData`, odpowiedź w trakcie otwierania `/login`, błędy pól na logowaniu, blokada przycisku, `autocomplete` haseł i znikanie błędu nazwy użytkownika przy poprawianiu. Nazwy grup mają numery KA (`standard_tests.md`). Po zepsuciu kodu w kopii każdy z nowych testów robi się czerwony.

Zmiany nazw względem wpisu z przystanku 2, potrzebne do czytania tabel K-2 i K-4:

| Było                                                  | Jest                                        |
| ----------------------------------------------------- | ------------------------------------------- |
| `account.test.ts`                                     | `index.test.ts`                             |
| `logout.test.ts`, late response for the previous user | `logout.test.ts`, next user in the same tab |
| `sessionEnd.test.ts`, a disabled account              | `sessionEnd.test.ts`, an inactive user      |

W dokumentacji doszło `make install` przed pierwszym `make full-check`, a opis pracy bez backendu, telemetrii, testów stron i celów zależnych od `prepare` zgadza się z kodem.

Zostaje bez zmian:

- Przy pustej `NUXT_PUBLIC_API_BASE_URL` żądania trafiają do frontendu, który odpowiada 200 z HTML. Rejestracja pokazuje wtedy, że konto powstało, a logowanie wraca na formularz bez komunikatu. To skutek odstępstwa z SN rozdz. 3, a generator zawsze wpisuje adres. SN rozdz. 8 opisuje teraz ten skutek. Najprostsza poprawka, czyli czytanie każdej odpowiedzi jako JSON, psuje rozpoznawanie awarii serwera z odpowiedzią w HTML, co pokazał test. [agent, C:90]
- Limitu 10 sekund z `app/plugins/api.ts` nie pilnuje żaden test. Sam mechanizm ma testy, a test stałej podglądałby implementację. [agent, C:90]
- Kto w trakcie wysyłania rejestracji sam przejdzie na `/login`, zobaczy komunikat, ale bez wpisanego emaila. [agent, C:90]
- `make run` w WSL słucha na wszystkich adresach. Na zwykłym hoście słucha na `localhost`. Tak działa CLI Nuxta, bo `localhost` z WSL nie jest widoczny na zewnątrz. [agent, C:80]
- Etap `build` kopiuje cały katalog, więc zmiana testu albo README buduje aplikację od nowa. Lista katalogów w `Dockerfile` wymagałaby zmiany przy każdym nowym katalogu Nuxta, na przykład `public/`. [agent, C:90]

Przebiegi po poprawkach:

| Co                                                                | Wynik                                                                                    |
| ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `make full-check COMPOSE="docker compose"` w packu                | kod 0, 144 testy, 0 podatności                                                           |
| `nuxt-pack-porty` wygenerowany od nowa                            | `frontend` i `backend` healthy, `migrate` w `Exited (0)`                                 |
| `make test`, `make test-integration`, `make happy-path` dwa razy  | 144, 8, 5 i 5 testów                                                                     |
| zapis do `.output/` w działającym kontenerze                      | odrzucony, proces działa jako `node`                                                     |
| zbudowana aplikacja w przeglądarce                                | rejestracja, złe hasło, komunikat nie wraca, `?redirect=/.//example.com` prowadzi na `/` |
| wylogowanie w trakcie ładowania w przeglądarce, `/me` podstawione | następna osoba widzi Ładowanie..., a potem swoje dane                                    |
| testy generatora, `ruff`, prettier, znaki zakazane                | czysto                                                                                   |

K-15: trzy wpisy z przystanków i wyniki review są w tym pliku, otwartych blokerów nie ma.

Do mojej decyzji, poza zakresem tej inicjatywy:

- P-46 z przystanku 3, nadal otwarte.
- `backend/README.md` packa FastAPI każe uruchomić `make full-check`, a o `make install` mówi dopiero dalej, tak jak README frontendu przed poprawką.
- Tabela w `README_OUTRO` (`generator/settings/readme.py`) mówi, że happy path działa przez frontend. Test bierze z frontendu stronę z adresem API, a rejestrację i logowanie wysyła klientem frontendu prosto do backendu.

Otwarte: krok 21, czyli sprzątanie.

## 2026-12-19, krok 21: sprzątanie i zamknięcie

Po review z kroku 20 kazałem posprzątać i zamknąć inicjatywę.

- `docker compose --profile test down -v --rmi local` w `nuxt-pack-porty`, `nuxt-pack-domyslny`, w packu i w kopii z kroku 18 kończy się kodem 0. Nie ma już ich kontenerów, baz ani obrazów.
- Z packa zniknęły `node_modules` i `.nuxt`, a `.output` w nim nie było. Lista 61 plików packa przed sprzątaniem i po nim jest taka sama.
- Testy generatora i `ruff` po sprzątaniu przechodzą.
- Katalogi obu projektów w `C:\wju\MyProjects` usuwam sam. Zostaje też obraz bazowy `node:26-trixie-slim`.
- Pułapki, które dotyczą każdego packa, agent zapisał w `agent_docs/memory/_przekrojowe.md`.

Poza tą inicjatywą zostają trzy pozycje z wpisu o kroku 20: błąd 500 bez nagłówka CORS w packu FastAPI (P-46), kolejność komend w `backend/README.md` i opis happy path w `README_OUTRO`.

Stan: zamknięta, pack jest gotowy, a projekt z packiem FastAPI działa w całości
