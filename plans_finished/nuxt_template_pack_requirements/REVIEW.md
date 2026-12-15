# Review: standard implementacji packa Nuxta

## 2026-12-15, start implementacji

Wywołaniem `thesis-plan-implement` zaakceptowałem `PLAN.md`. Agent porównał pliki cytowane w planie z ich stanem na dysku i wszystkie fakty się zgadzały. Testy generatora przed zmianą były zielone.

W trakcie pracy zmieniałem równolegle `main.py`, `generator/core/core.py` i `generator/cli/`. Agent tych plików nie dotykał. Od tej zmiany `Core` dostaje ścieżkę konfiguracji jako argument, więc F-8 jest nieaktualne, a skrypt z kroku 4 nie musi jej podmieniać w pamięci (D-17).

## 2026-12-15, krok 1: wyniki próbnego projektu

Środowisko: Windows 11, Node.js 24.18.0, npm 12.2.0. W kontenerze `node:26-trixie-slim`, czyli Node.js 26.15.0 i npm 11.21.3. Wersje paczek jak w `SHAPE.md`, D-5 i D-18: Nuxt 4.7.1, TypeScript 6.0.3, Vue 3.5.47, ESLint 10.17.0, Vitest 5.1.2, Zod 4.6.7, Knip 6.56.0.

| Sprawdzenie | Wynik        | Co wyszło                                                                                                |
| ----------- | ------------ | -------------------------------------------------------------------------------------------------------- |
| P-1         | potwierdzone | po przypięciu `@testing-library/dom` 9.3.4, bez niego były dwie wersje                                   |
| P-2         | potwierdzone | `eslint .` wymaga `--max-warnings 0`, inaczej `eslint-disable` daje tylko ostrzeżenie i kod 0            |
| P-3         | potwierdzone | błąd typu zgłoszony w pliku `.vue` i w każdym z czterech katalogów testów                                |
| P-4         | potwierdzone | `eval` w `.ts` i w `<script setup>` oraz `v-html` w szablonie zgłoszone, z ESLint 10                     |
| P-5         | potwierdzone | build bez zmiennej się udaje, z ostrzeżeniem `NUXT_B5032`                                                |
| P-6         | potwierdzone | adres stoi w HTML, a po restarcie z inną wartością jest nowy, bez budowania                              |
| P-7         | potwierdzone | bez zmiennej serwer kończy się kodem 1 i błędem `NUXT_E8014` z jej nazwą                                 |
| P-8         | potwierdzone | nieznany adres ma status HTTP 200, a przeglądarka pokazuje `error.vue`. Nieznany plik w `/_nuxt/` ma 404 |
| P-9         | potwierdzone | adres API z `overrides` w konfiguracji testu, bez pliku środowiskowego. Pusty projekt kończy się kodem 1 |
| P-10        | potwierdzone | 400 i 401, 500 oraz brak odpowiedzi rozróżnione, każde żądanie wysłane raz                               |
| P-11        | potwierdzone | wymaga `.gitignore` z `.nuxt/` i `.output/`, listy plików ESLint i wyjątku dla `vue-tsc`                 |
| P-12        | do decyzji   | 14 podatności w narzędziach, rozstrzygnięte niżej                                                        |
| P-13        | potwierdzone | rozjazdy dotyczą tylko adresu email, lista niżej                                                         |
| P-14        | potwierdzone | strona działa na porcie 3100 i ma adres z `.env.local`                                                   |
| P-15        | potwierdzone | build, start jako `node`, healthcheck i testy działają w `node:26-trixie-slim`                           |

Każdy test i każda reguła były choć raz czerwone: po celowym błędzie w kodzie, wyłączeniu poprawki albo zmianie `retry` na 1.

### Zachowania, które dokument ma podać

- Pusta wartość `NUXT_PUBLIC_API_BASE_URL` nie zatrzymuje zbudowanego serwera, a żądania trafiają wtedy do frontendu.
- `nuxt dev` bez zmiennej albo ze wskazanym plikiem, którego nie ma, wstaje i ostrzega, ale każda strona odpowiada kodem 500 z nazwą zmiennej. To więcej, niż mówi dokumentacja (F-20) i ryzyko z planu. D-4 się nie zmienia, bo proces nadal działa.
- W związku z tym odpowiedź na pytanie 10 z `QUESTIONS.md` jest zaliczona także wtedy, gdy oprócz ostrzeżenia wymienia kod 500.

### P-13: rozjazdy walidacji

Na 41 wartościach sprawdzonych w `registerSchema` i w `UserCreate` packa FastAPI:

- formularz przepuszcza, a backend odrzuca: `jan@firma.local`, `jan@firma.test`, `jan@firma.invalid`,
- formularz odrzuca, a backend przyjmuje: znaki spoza ASCII przed `@` i w domenie, `!` i `#` przed `@`, jednoliterowa końcówka domeny, spacje na brzegach i zapis `Jan <jan@example.com>`,
- puste `username` formularz przyjmuje i wysyła żądanie bez tego pola, zgodnie z ustaleniem.

Długości są zgodne po obu stronach granicy: email 254 i 255, hasło 7, 8, 128 i 129, nazwa 2, 3, 64 i 65. Hasło z 4 emoji odrzucają obie strony.

### Poprawki znalezione przy próbnym projekcie

- `useAsyncData` opakowuje błąd. Gdy ma on własne `cause`, w opakowaniu zostaje ta przyczyna, a `ApiError` ginie, więc layout pokazywał błąd serwera zamiast braku połączenia. `ApiError` trzyma teraz błąd `ofetch` w polu `source`, a `getApiErrorMessage` wyjmuje `ApiError` z `cause`. Pierwotna przyczyna nadal jest dostępna, więc to nie odstępstwo od `standard_errors.md`. [agent, C:100]
- Konfiguracja skanu bezpieczeństwa, która usuwała reguły po dołożeniu własnych, była zielona także z `eval`. Dokument podaje wersję, która zgłasza błąd. [agent, C:100]
- Reguła docstringów wymaga `tooling: true` w konfiguracji `@nuxt/eslint`, bo dopiero wtedy ładuje się wtyczka `jsdoc`. [agent, C:100]

## 2026-12-15, P-12: podatności w narzędziach

`npm audit` zgłosił jedną podatność wysoką w `tar` i 13 średnich, które pochodzą z `glob` i `minimatch`. Wszystkie są w narzędziach do budowania i testów, a w `.output/` ich nie ma. Poprawione wersje istnieją, ale paczki nadrzędne ich nie dopuszczają, więc `npm audit fix` nic nie zmienia.

Zdecydowałem, że `package.json` wymusza poprawione wersje polem `overrides`: `tar` 8.1.8, `glob` 14.0.9, `editorconfig` 4.0.3 i `readdir-glob` 4.0.0. Po tej zmianie i instalacji od zera `npm audit` zgłasza 0 podatności, a P-1 do P-6, P-9, P-11 i P-15 przeszły ponownie. Wpis w `overrides` znika, gdy paczka nadrzędna sama podniesie wersję.

## 2026-12-15, kroki 2-4: manifest, adres backendu i przebieg generatora

Generator z konfiguracją z kroku 4 skończył się kodem 0 i przeszedł 14 kroków. Wynik K-7:

- `frontend/.env.local.example` ma `NUXT_PUBLIC_API_BASE_URL=http://localhost:18000`, a `frontend/.env` jest pusty,
- `frontend/.env.local` istnieje i ma tyle samo bajtów co wzór. Agent go nie otwierał, bo moje globalne ustawienia zabraniają mu czytania tych plików. Wartość potwierdza `docker compose config`,
- `docker compose config` kończy się kodem 0, a usługa `frontend` dostaje tę zmienną i port `127.0.0.1:3100`,
- w `frontend/` nie ma `.gitkeep` ani niepodmienionych tokenów.

Przebieg był przed powstaniem `standard_nuxt.md`, więc brak dokumentu w projekcie potwierdza dopiero drugi przebieg, opisany niżej.

Testy generatora po zmianie packa są zielone. `git status` pokazuje zmiany w `tests/`, `generator/`, `main.py`, `makefile` i `docs/phase-1-docs/`. Robiłem je sam w tym samym czasie i dotyczą CLI oraz portów.

## 2026-12-15, dodatkowe sprawdzenia przed dokumentem

Zdanie z wpisu o kroku 1, że każdy test był choć raz czerwony, nie dotyczyło plików w `test/integration` i `test/happy-path`. Służyły tylko do sprawdzenia typów i nikt ich nie uruchomił. Dokument opisuje te testy, więc agent uruchomił je naprawdę: próbny projekt trafił do projektu wygenerowanego w kroku 4 i działał w kontenerach razem z backendem FastAPI, na portach 3100 i 18000. Wersje jak w kroku 1.

| Sprawdzenie | Co było uruchomione                                   | Wynik                                                               |
| ----------- | ----------------------------------------------------- | ------------------------------------------------------------------- |
| P-16        | `make test`, `make test-integration`                  | 28 i 4 testy zielone, integracyjne czerwone po zatrzymaniu backendu |
| P-17        | `make happy-path` dwa razy pod rząd                   | zielone, czerwone przy złym porcie, złym `Origin` i bez backendu    |
| P-18        | logowanie w przeglądarce przez prawdziwy CORS         | działa, obcy adres w `?redirect=` kończy się na `/`                 |
| P-19        | nieważny token na `/notes` w przeglądarce             | logowanie z komunikatem, po zalogowaniu powrót na `/notes`          |
| P-20        | `make run` bez plików środowiskowych                  | make zatrzymuje się przed startem, a inne cele działają             |
| P-21        | `nuxt dev` na zajętym porcie                          | przechodzi na 3000 albo wstaje obok kontenera pod tym samym adresem |
| P-22        | drugie 401 po przekierowaniu, zmiana użytkownika      | adres powrotu zostaje, danych poprzedniego użytkownika nie widać    |
| P-23        | pełny adres podany klientowi zamiast ścieżki          | `ofetch` pomija `baseURL` i wysyła token pod ten adres              |
| P-24        | Prettier z domyślnym stylem zamiast ustawień próbnych | P-2, P-3, P-4, P-9, P-11 i P-12 bez zmian                           |

Testy z P-22 w pierwszej wersji przechodziły także z zepsutym kodem, więc agent napisał je od nowa. Teraz każdy z nich, a także testy adresu powrotu, odpowiedzi 403 i pustego `username`, był czerwony po celowym zepsuciu kodu.

P-17 pokazało też błąd w samym teście. Porównanie `http://localhost:1` z początkiem adresu `http://localhost:18000` przechodziło, więc test musi porównywać całą wartość razem z cudzysłowem.

Ustalenia, których nie ma w planie, a dokument je zapisuje:

- adres powrotu sprawdza jedna funkcja w `app/utils/redirectPath.ts`. Plan nie podawał na to pliku. [agent, C:100]
- `make run` bierze port frontendu z głównego `.env` projektu, w którym są tylko porty. [agent, C:100]
- sesję kończy 403 z `detail` równym `Inactive user`, a nie każde 403. Przyszły endpoint może odmawiać dostępu z innego powodu. [agent, C:100]
- drugi błąd 401 po zakończeniu sesji jest pomijany, bo inaczej adresem powrotu stawało się samo logowanie. [agent, C:100]
- usługa `frontend-test` dostaje adresy w sieci kontenerów i oba porty hosta przez `environment`. [agent, C:100]
- Prettier ma domyślny styl, bo wymaga tego `standard_formatting.md`. [agent, C:100]

Dokument nazywa dwa odstępstwa, których nie było na liście w planie. Wynikają z przyjętych wcześniej decyzji:

- `standard_config.md`: pusta albo źle wpisana wartość adresu API nie zatrzymuje zbudowanego serwera (D-9, F-21),
- `standard_security.md`: `make security` nie szuka wpisanych sekretów, bo `eslint-plugin-security` tego nie robi, a frontend nie ma żadnego sekretu.

## 2026-12-15, kroki 5-7: dokument, mapa standardów i zmiany po mojej stronie

Powstał `standard_nuxt.md`, a `docs/standards/README.md` i `AUTHOR_CHANGES.md` mają zmiany z planu. `AUTHOR_CHANGES.md` ma dodatkowo `4-architektura.md` rozdz. 19.4, bo też wymienia testy z weryfikacji, a planu nie objął. Uwaga o `standard_tests.md` i `standard_code_quality.md` jest na końcu tego pliku, bo reguł w standardach ta inicjatywa nie zmienia.

Drugi przebieg generatora, już z dokumentem w packu, skończył się kodem 0. W `frontend/` są tylko cztery pliki środowiskowe, bez `standard_nuxt.md`, `.gitkeep` i tokenów. `docker compose config` kończy się kodem 0 i pokazuje adres z portem 18000.

Testy generatora i `make lint` przechodzą, obie komendy z K-6 też. Komunikaty z sekcji 13 są identyczne z tabelą w `SHAPE.md`, a wersje z sekcji 5 z `package.json` próbnego projektu. Agent porównał je skryptem.

### K-1: decyzje z `SHAPE.md` i miejsce w dokumencie

Nazwy grup są z sekcji Wymagania funkcjonalne, a numery to sekcje `standard_nuxt.md`.

- Kierunek, znane technologie i nazwane odstępstwo: 3.
- Wersje, Nuxt i TypeScript przypięte oraz poprawiony manifest: 5.
- Wersje, Node.js 26 w obrazie i zakres na hoście: 5, 16.
- Token, aplikacja tylko w przeglądarce i adres z portem hosta: 8.
- Token, `sessionStorage` i jego zachowanie: 10.
- Token, 401 z komunikatem i powrotem na stronę w obrębie aplikacji: 9, 10, 11.
- Token, 403 `Inactive user`: 9, 10. Reguła obejmuje każde żądanie z tokenem, a nie tylko `/api/v1/auth/me`, bo wyłączone konto może trafić na to samo w dowolnym endpoincie.
- Token, 500 i brak odpowiedzi nie wylogowują: 10, 11.
- Token, po rejestracji logowanie z komunikatem i emailem, bez automatycznego logowania: 10, 11.
- Strony, cztery adresy: 11.
- Strony, zawartość strony aplikacji: 11.
- Strony, ochrona jedną linią i decyzja po stronie backendu: 11.
- Strony, polskie teksty w kodzie: 11.
- Formularze, Zod, typ ze schematu i reguły pól: 12.
- Formularze, sprawdzenie po wysłaniu i błędy przy polach: 12.
- Formularze, tabela komunikatów: 13.
- Wygląd, Tailwind i granica pierwszej wersji: 5, 14.
- Stan aplikacji, Pinia: 5, 7, 10.
- Testy, osobny cel `test-integration` poza `make test`: 6, 15.
- Testy, cel w weryfikacji generatora: 15 i `AUTHOR_CHANGES.md`.
- Testy, happy path bez przeglądarki: 15.
- Testy, formularze i strony w `make test`: 15.
- Struktura, katalogi w `app/`: 7.
- Struktura, katalogi testów: 7, 15.
- Struktura, nowa funkcja i test rozszerzalności: 7, 17.
- Narzędzia, `lint` i `format`: 6.
- Narzędzia, `security`, zakaz `v-html` i fałszywy alarm: 6.
- Narzędzia, Testing Library: 15.
- Ustalenia drobne 1-5: 11, 10, 12, 12, 12.
- Ustalenie drobne 6, limit czasu i brak ponawiania: 9.
- Ustalenie drobne 7, adres API: 8. Zdanie, że brak zmiennej zatrzymuje start, dotyczy zbudowanego serwera. Wyjątek dla `make run` wynika z D-4 i stoi też w sekcji 3.
- Ustalenia drobne 8 i 9, serwer Node i `make run`: 8, 16.
- Ustalenia drobne 10-12, npm, testy, typy, Knip i audyt: 5, 6.
- Ustalenia drobne 13 i 14, styl magazynów i telemetria: 7, 8.
- Kontener, healthcheck i brak oczekiwania na backend: 16.
- Dokument, kto go czyta i co opisuje README części: 1, 2.
- Dokument, odesłania, odstępstwa i źródła: 2, 3, 18.
- Port backendu w sieci Dockera: 15.

Braków nie ma. Dwie różnice w treści są opisane przy swoich punktach.

K-2: sekcja 4 ma 11 wierszy, a każdy prowadzi do istniejącej sekcji.

## 2026-12-15, krok 8: pytania do świeżego agenta

Agent bez dostępu do planu, `SHAPE.md` i oczekiwanych odpowiedzi odpowiedział na 15 pytań z `QUESTIONS.md`. Każda odpowiedź zgadza się z oczekiwaną i wskazuje sekcję dokumentu, więc K-3 jest spełnione.

Dostał też polecenie, żeby wypisać miejsca niejasne i sprzeczne. Zgłosił 16, a wszystkie poza portem 8000 i celem `test-integration` były do poprawienia w dokumencie. Te dwie reguły czekają na moje zmiany z `AUTHOR_CHANGES.md`, więc dokument podaje teraz, skąd są i gdzie jest ich miejsce.

Poprawki, które wymagały przebiegu na próbnym projekcie, w wersjach jak w kroku 1:

| Sprawdzenie | Co było uruchomione                                          | Wynik                                                       |
| ----------- | ------------------------------------------------------------ | ----------------------------------------------------------- |
| P-25        | `make full-check` w katalogu części, bez generatora i plików | zielone z deweloperskim `docker-compose.yml`, od zera       |
| P-26        | ponowna próba i ponowne wejście na stronę                    | ładowanie widać, danych poprzedniej osoby nie               |
| P-27        | komunikat wybierany po `detail`                              | nieznane `detail` przy 403 dostaje tekst o błędzie serwera  |
| P-28        | wyjątek w skanie bezpieczeństwa z powodem w polu `name`      | alarm znika tylko we wskazanym pliku                        |
| P-29        | happy path z frontendem uruchomionym 8 sekund później        | zielone, a czerwone po 30 sekundach, gdy frontend nie wstał |

Testy z P-26 i P-27 były czerwone po zepsuciu kodu.

Ustalenia z tej rundy:

- Tekst dla nieprzewidzianego błędu to: Wystąpił nieprzewidziany błąd. Odśwież stronę. Wybrałem go sam, bo treść komunikatów jest pytaniem blokującym.
- Katalog części ma deweloperski `docker-compose.yml`, bo wymaga go `4-architektura.md` rozdz. 13.2. Poprzednia wersja dokumentu twierdziła, że w packu go nie ma. [agent, C:100]
- Komunikat wybiera się po `detail`, a nie po statusie. Ten sam status z innym powodem nie pokaże więc złego tekstu. [agent, C:100]
- Komunikat na `/login` znika po wysłaniu formularza, a happy path czeka na frontend do 30 sekund. [agent, C:100]
- Sekcja 3 nazywa jeszcze dwa odstępstwa: `make run` czyta tylko `.env.local`, a walidacja emaila nie daje tych samych wyników co w backendzie. Drugie wynika z D-3. [agent, C:100]

## 2026-12-15, review zmiany

Review zrobił `thesis-dod-review` w sesji, która pisała zmianę. Blokerów nie ma.

Ustalenia:

- Poprawka, `standard_nuxt.md`, sekcja 12. `2-specyfikacja.md` rozdz. 10.1 wymaga we frontendzie tych samych reguł, a dokument mówił tylko, że walidacja się różni. Dopisane, że reguła jest ta sama, a różni się rozumienie poprawnego adresu w bibliotekach. Wybór `z.email()` to D-3.
- Ryzyko, strona rejestracji, strażnik `guest`, wylogowanie i `error.vue`. Próbny projekt nie miał ich w pełnej postaci, więc opis z sekcji 10 i 11 sprawdzi dopiero implementacja packa. Wymaga tego checklista dokumentu.
- Ryzyko, `generator/`. Równolegle zmieniały się `core.py` i `cli/`, a generator był odpalony przed tą zmianą. Pliki packa, które czyta generator, są od tamtego przebiegu bez zmian, a testy generatora przechodzą na aktualnym kodzie.
- Ryzyko, `AUTHOR_CHANGES.md`. Dopóki punkty 1-9 nie wejdą do dokumentów fazy 1, port 8000 i cel `test-integration` stoją tylko w standardzie packa.

Weryfikacja:

| Standard                       | Stan                                                                              |
| ------------------------------ | --------------------------------------------------------------------------------- |
| `standard_formatting.md`       | komendą: prettier, znaki zakazane i `make lint` czyste                            |
| `standard_documentation.md`    | ręcznie: stan obecny, bez śladów wersji; README części jeszcze nie ma             |
| `standard_agentic_workflow.md` | ręcznie; `.claude/` bez zmian                                                     |
| `standard_agent_docs.md`       | ręcznie: plan bez zmian po akceptacji, dziennik tylko dopisywany                  |
| `standard_config.md`           | komendą: `docker compose config`, start bez zmiennej (P-5, P-7)                   |
| `standard_security.md`         | komendą: porty na `127.0.0.1`, użytkownik `node`, obcy adres powrotu (P-15, P-18) |
| `standard_architecture.md`     | ręcznie: przykład `notes` nie zmienia istniejących plików                         |

Pominięte: `standard_code_quality.md`, `standard_tests.md`, `standard_errors.md`, `standard_logging.md`, `standard_naming.md` i `standard_database.md`, bo w repozytorium nie powstał kod aplikacji. Reguły z nich są w dokumencie, a na próbnym projekcie przeszły `make full-check`, `make test-integration` i `make happy-path`.

Definition of Done:

| Kryterium | Wynik                                                                                  |
| --------- | -------------------------------------------------------------------------------------- |
| K-1, K-2  | spełnione, lista i sekcja 4 w kroku 8                                                  |
| K-3       | spełnione, 15 z 15                                                                     |
| K-4, K-5  | spełnione, wyniki P-1 do P-15 w kroku 1                                                |
| K-6       | spełnione po poprawce z tego review                                                    |
| K-7       | spełnione, drugi przebieg z dokumentem w packu                                         |
| K-8       | testy przechodzą; zmiany w `tests/` są z równoległej pracy nad generatorem, nie agenta |
| K-9       | spełnione, 11 pozycji; numery linii sprawdzone ponownie                                |
| K-10      | spełnione, 5 plików w packu, próbny projekt usunięty                                   |
| K-11      | spełnione                                                                              |

Werdykt: `ready after minor fixes`, zakres: cała inicjatywa. Poprawka jest wprowadzona, a ryzyka są do mojej decyzji.

Sprzątanie: zniknęły próbny projekt, kontenery, obrazy, sieć i wolumeny. W katalogu tymczasowym sesji zostały dwa wygenerowane projekty, bo hook nie pozwala agentowi kasować plików `.env`.

Wpisu w `agent_docs/memory/` nie ma, bo cała wiedza z tej inicjatywy stoi w `standard_nuxt.md`. [agent, C:100]

## 2026-12-15, przed zamknięciem

`PROMPTS.md` ma trzy nowe wpisy z tej sesji: polecenie i dwie odpowiedzi na pytania. Nie ma w nich sekretów ani danych osobowych.

Inicjatywa zostaje otwarta, bo czekają na mnie decyzje, które agent podjął sam po akceptacji planu i które zmieniają zachowanie aplikacji:

- sesję kończy 403 tylko z `detail` równym `Inactive user`,
- komunikat wybiera się po `detail`, a nie po statusie,
- komunikat na `/login` znika po wysłaniu formularza,
- konto z adresem, który przyjmuje tylko backend, nie zaloguje się przez formularz (skutek D-3).

## 2026-12-15, zamknięcie

Zaakceptowałem cztery decyzje z poprzedniego wpisu i kazałem zamknąć inicjatywę. `standard_nuxt.md` się przez to nie zmienia.

Poza tą inicjatywą zostają zmiany z `AUTHOR_CHANGES.md`, które wprowadzam sam, oraz sprawdzenie rejestracji, strażnika `guest`, wylogowania i strony błędu, które zrobi implementacja packa.

Stan: zamknięta, dokument jest gotowy, a decyzje agenta zaakceptowane
