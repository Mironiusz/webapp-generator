# Plan: standard implementacji packa Nuxta

Stan dokumentu: 2026-12-15

## Cel

Powstaje `template_packs/frontend_nuxt/standard_nuxt.md` z regułami, według których agent napisze pack, a pack deklaruje wersje, które działają razem, i przekazuje frontendowi adres backendu. Założenia o narzędziach sprawdzam na próbnym projekcie, zanim trafią do dokumentu. Zakres i kryteria są w `PRD.md`, a treść decyzji z wywiadu w `SHAPE.md`.

## Fakty

Wszystkie ustalenia są z 2026-12-15. Dokumentację Nuxta czytałem w wersji z tagu `v4.7.1`, katalog `docs/` w `github.com/nuxt/nuxt`, dalej jako `nuxt:<plik>`.

### Generator i repozytorium

- F-1. Plik obok `manifest.yaml` nie trafia do projektu i nie psuje rejestru. Źródło: `generator/registry/resolver.py:51`, `generator/planning/planner.py:75`.
- F-2. Dziś z packa frontendu trafia do projektu jeden plik, `frontend/.gitkeep`. Źródło: plan generacji zbudowany z obecnych packów, bez zapisu plików.
- F-3. Planner bierze pliki, które widzi git: śledzone i nowe, których git nie ignoruje, bez usuniętych z dysku. Nowych plików nie trzeba dodawać do indeksu przed sprawdzeniem. Źródło: `generator/planning/planner.py:18`, `generator/planning/planner.py:53`.
- F-4. `.env` części bez sekretów powstaje pusty, a `.env.local` powstaje z `.env.local.example` po podmianie tokenów. Pozostawiony `{{...}}` kończy krok błędem. Źródło: `generator/configuration/normalization.py:41`, `generator/pipeline/steps/step_3.py:50`, `generator/pipeline/steps/step_3.py:64`.
- F-5. Brak pliku z `env_file` kończy komendę Docker Compose błędem. Źródło: `docker compose config` w wersji 5.8.1 -> kod 1, `env file ... not found`.
- F-6. Gdy zmienna jest w kilku plikach `env_file`, wygrywa ostatni z listy. Źródło: https://docs.docker.com/reference/compose-file/container-spec/.
- F-7. Kroki 5-10 tylko piszą do logu, a krok 11 woła `docker compose down`. Pełny przebieg wymaga więc działającego Dockera, ale nie buduje obrazów i przejdzie mimo braku `Dockerfile`. Źródło: `generator/pipeline/pipeline.py:126`, `generator/pipeline/steps/step_11.py`. Docker Desktop był przy pisaniu planu wyłączony: `docker version` -> brak połączenia z API.
- F-8. Ścieżka konfiguracji jest wpisana w kod i prowadzi do `C:\wju\MyProjects\projekt_testowy`, który już istnieje i nie jest pusty. Źródło: `generator/core/core.py:19`, `generator/cli/example_config_file.yaml`.
- F-9. Testy generatora przechodzą przed zmianą. Źródło: `venv/Scripts/python -m pytest` -> 367 passed.
- F-10. Wersje 4.6.2 i 7.0 stoją też w danych testowych, które nie czytają manifestu packa. Nie wymagają zmiany. Źródło: `tests/conftest.py:16`, `tests/data/template_packs/test_frontend/manifest.yaml:6`.
- F-11. Backend FastAPI słucha w kontenerze na 8000, a contribution packa Django do `docker-compose.yml` jest pusta, więc reguła wspólnego portu z niczym nie koliduje. Źródło: `template_packs/backend_fastapi_sqlite/contributions/docker-compose.yml:25`, rozmiar pliku Django 0 bajtów.
- F-12. Hook pozwala rekursywnie skasować tylko `node_modules`, `.nuxt`, `.output` i `dist`. Źródło: `.claude/hooks/block_dangerous_commands.py:30`.
- F-13. `make lint` w katalogu głównym pomija `template_packs/`, więc dokument sprawdza się osobną komendą. Źródło: `.prettierignore`, `standard_formatting.md`, sekcja Markdown.

### Wersje

- F-14. Każda wersja z D-5 i z `SHAPE.md` istnieje w rejestrze npm, a zadeklarowane `peerDependencies` się nie wykluczają. Źródło: `registry.npmjs.org`, metadane każdej z nich. Wspólnej instalacji jeszcze nikt nie zrobił, to P-1.
- F-15. Parser lintera w najnowszej wersji 8.76.0 wspiera TypeScript `>=4.8.4 <6.1.0`, a `@nuxt/eslint-config` 1.17.0 z niego korzysta. Źródło: rejestr npm, `@typescript-eslint/parser`.
- F-16. `vue-tsc` nie działa z TypeScriptem 7. Źródło: https://nuxt.com/docs/4.x/guide/concepts/typescript.
- F-17. `@testing-library/vue` 8.1.0 ma w zależnościach `@testing-library/dom` `^9.3.3`, a `@testing-library/user-event` 14.6.15 przyjmuje każdą od 7.21.4. W projekcie mogą się więc znaleźć dwie wersje. Źródło: rejestr npm.
- F-18. Obraz `node:26-trixie-slim` istnieje i wskazuje na Node.js 26.15.0. Źródło: Docker Hub, oba tagi mają ten sam skrót obrazu.

### Nuxt

- F-19. Wartość w `runtimeConfig` może być schematem Zoda. Gdy schemat nie ma wartości domyślnej, zbudowany serwer nie startuje bez zmiennej. Źródło: `nuxt:3.guide/6.going-further/10.runtime-config.md`, sekcja Validating With a Schema.
- F-20. `nuxt dev` i `nuxt build` przy brakującej wartości tylko ostrzegają. To obala część ustalenia drobnego nr 7 z `SHAPE.md`, więc wróciło do mnie jako pytanie (D-4). Źródło: jak F-19.
- F-21. Start sprawdza tylko typ wartości i to, czy jest. Formatu adresu nie sprawdza. Źródło: jak F-19.
- F-22. `nuxt dev` czyta `.env.local` po podaniu `--dotenv .env.local`, a zbudowany serwer nie czyta żadnego pliku. Źródło: `nuxt:2.directory-structure/2.env.md`.
- F-23. Zbudowany serwer uruchamia `node .output/server/index.mjs`, słucha na `0.0.0.0` i porcie z `PORT`, domyślnie 3000, i powinien mieć `NODE_ENV=production`. Źródło: `nuxt:1.getting-started/18.deployment.md`.
- F-24. Własny klient API to według dokumentacji wtyczka, która podaje `$api`, a strona pobiera dane przez `useAsyncData`. Źródło: `nuxt:3.guide/5.recipes/3.custom-usefetch.md`.
- F-25. Strona bez wskazanego layoutu dostaje `app/layouts/default.vue`, a strażnicy są ładowani tylko z pierwszego poziomu `app/middleware/`. Źródło: `nuxt:2.directory-structure/1.app/1.layouts.md`, `nuxt:2.directory-structure/1.app/1.middleware.md`.
- F-26. Testy w środowisku Nuxta opisuje `defineVitestProject`, a pozostałe są zwykłym projektem Vitesta ze środowiskiem `node`. Do kontekstu typów aplikacji należy domyślnie tylko `test/nuxt/`. Źródło: `nuxt:1.getting-started/19.testing.md`.
- F-27. `error.vue` pokazuje się w przeglądarce dla błędu z `fatal: true`. Dokumentacja nie mówi wprost, co widać i jaki jest status pod nieznanym adresem w trybie SPA. Źródło: `nuxt:1.getting-started/14.error-handling.md`. Rozstrzyga to P-8.
- F-28. Telemetrię wyłącza `NUXT_TELEMETRY_DISABLED=1`. Źródło: README `github.com/nuxt/telemetry`.

### Pozostałe narzędzia

- F-29. Zod 4.6.7 liczy długość tekstu w punktach kodowych, tak jak Python. Hasło z 4 emoji odrzuci więc tak samo jak backend, inaczej niż zwykłe `length` z tabeli rozjazdów w `SHAPE.md`. Źródło: `zod@4.6.7/v4/core/checks.js:265` i `:288`, https://zod.dev/api.
- F-30. Domyślny `z.email()` przepuszcza przed znakiem `@` tylko litery ASCII, cyfry, kropkę i znaki `_`, `'`, `+`, `-`. Źródło: `zod@4.6.7/v4/core/regexes.js:34`. Porównania z regułą backendu na tych samych adresach jeszcze nie było, to P-13.
- F-31. Knip czyta listę automatycznych importów z `.nuxt/imports.d.ts` i `.nuxt/components.d.ts`. Źródło: `knip@6.56.0/dist/plugins/nuxt/index.js`.
- F-32. Reguła `vue/no-v-html` istnieje i należy do zestawu `flat/recommended`. Źródło: https://eslint.vuejs.org/rules/no-v-html.html.
- F-33. `eslint-plugin-security` ma gotową konfigurację `configs.recommended`. README podaje tylko dolną granicę wersji ESLint. Źródło: https://github.com/eslint-community/eslint-plugin-security. Działanie z ESLint 10 sprawdza P-4.
- F-34. Tailwind 4 to wtyczka `@tailwindcss/vite` i plik CSS z `@import "tailwindcss"`. Wtyczka prettiera potrzebuje opcji `tailwindStylesheet` i stoi na liście wtyczek ostatnia. Źródło: https://tailwindcss.com/docs/installation/framework-guides/nuxt, https://github.com/tailwindlabs/prettier-plugin-tailwindcss.
- F-35. Startowy projekt Nuxta wpisuje `vue` i `vue-router` jako własne zależności, obok `nuxt`. Źródło: `github.com/nuxt/starter`, gałąź `v4`, `package.json`.

## Miejsce poprawki

- Wersje: `template_packs/frontend_nuxt/manifest.yaml`, bo tam powstaje zła deklaracja.
- Adres backendu: pliki środowiskowe części i `env_file` usługi w contribution packa. Generator działa poprawnie, brakuje mu tylko `.env.local.example`.
- Reszta: nie dotyczy, nowa funkcjonalność.

## Decyzje

### Moje odpowiedzi z 2026-12-15

- D-1. Dane zalogowanego użytkownika pobiera `app/layouts/default.vue`. Strażnik sprawdza tylko, czy jest token. Layout pokazuje ładowanie albo błąd z ponowną próbą, a stronę dopiero po sukcesie. `/login` i `/register` mają `app/layouts/public.vue`.
- D-2. Komunikat i email dla `/login` leżą w magazynie sesji Pinii. Adres powrotu stoi w `?redirect=` i prowadzi tylko w obręb aplikacji.
- D-3. Email sprawdza domyślny `z.email()`. Bardzo nietypowy adres może zostać odrzucony w formularzu.
- D-4. Cel `run` w makefile ma `.env.local` jako zależność, więc bez pliku kończy się błędem. Gdy w pliku brakuje zmiennej, zostaje ostrzeżenie Nuxta. Natywny sposób wygrywa tu ze `standard_config.md`, sekcja Błędna konfiguracja zatrzymuje start, i tylko przy `make run`.
- D-5. Dochodzą paczki, bez `@testing-library/jest-dom`: `eslint` 10.17.0, `@pinia/nuxt` 1.0.3, `@tailwindcss/vite` 4.3.5, `eslint-config-prettier` 10.2.0, `prettier-plugin-tailwindcss` 0.8.1, `@testing-library/vue` 8.1.0, `@testing-library/user-event` 14.6.15, `@vue/test-utils` 2.6.0 i `ofetch` 1.5.1.
- D-6. Testy ma jedna usługa `frontend-test` z profilem `test`. Cele `test`, `test-integration` i `happy-path` uruchamiają ją z inną komendą.
- D-7. Podział decyzji na pliki jest regułą dokumentu. Listę zawiera krok 5.
- D-8. Mapa standardów dostaje regułę ogólną, bez nazwy packa i technologii: przy pracy nad konkretnym packiem agent sprawdza jego katalog i stosuje standard, który tam znajdzie. To rozszerza K-11 o jedną zmianę w mapie, poza usunięciem dwóch punktów.

### Decyzje agenta

- D-9. Adres API to `runtimeConfig.public.apiBaseUrl` ze schematem `z.string()`. `z.url()` sugerowałby sprawdzenie, którego start nie robi (F-21). Wartość nie ma ścieżki, bo kontrakt podaje pełne ścieżki, a endpointy health są bez prefiksu. [agent, C:100]
- D-10. `.env.example` jest pusty, a `.env.local.example` ma jedną linię. `.gitkeep` z katalogu części znika, bo katalog przestaje być pusty, a plik trafiałby do projektu (F-2). [agent, C:100]
- D-11. Klienta HTTP buduje funkcja `createApiClient` z jawnymi importami i `ofetch`, bo ten sam klient działa w teście happy path, czyli poza Nuxtem (`4-architektura.md` rozdz. 12.5). Wtyczka `app/plugins/api.ts` podaje go aplikacji jako `$api`. [agent, C:100]
- D-12. 401 oznacza nieważną sesję, gdy żądanie miało nagłówek `Authorization`. Bez niego to zwykły błąd dla strony. Klient nie zna przez to listy chronionych ścieżek. [agent, C:100]
- D-13. Podstawione odpowiedzi API stoją w `test/fixtures/apiResponses.ts`, a test podmienia `fetch` przez `vi.stubGlobal`. Osobna biblioteka do atrap nie jest potrzebna. [agent, C:100]
- D-14. Konfiguracja lintera włącza to, czego wymaga `standard_code_quality.md`: złożoność do 10, zakaz komentarzy wyłączających reguły i docstring przy nazwanej funkcji. [agent, C:100]
- D-15. Wersja packa zostaje 0.0.1, bo pack nie ma jeszcze kodu. [agent, C:100]
- D-16. Próbny projekt działa na Node.js 24.18 z hosta, a budowanie i start dodatkowo w `node:26-trixie-slim`, bo dokument mówi o obu. [agent, C:100]
- D-17. Generator sprawdza skrypt z katalogu tymczasowego, który podmienia ścieżkę konfiguracji w pamięci. Kod generatora i `projekt_testowy` zostają nietknięte (F-8). Porty 3100 i 18000 pokazują, że do projektu trafia port z konfiguracji, a nie domyślny. [agent, C:100]
- D-18. Dochodzą `vue` 3.5.47 i `vue-router` 5.7.1 jako jawne zależności, bo tak robi startowy projekt Nuxta (F-35). Nie było ich na liście z D-5. [agent, C:100]
- D-19. Zdania do dokumentów fazy 1 i opis zmian w generatorze trafiają do `AUTHOR_CHANGES.md` w katalogu inicjatywy. [agent, C:100]

### Odstępstwa od standardów, które nazwie dokument

- `standard_architecture.md`, Biblioteki: Pinia i Zod mimo małej skali. Powód: kierunek z `SHAPE.md`.
- `standard_architecture.md`, Układ katalogów bierze się z frameworka: `app/schemas`, `app/types`, `test/integration` i `test/happy-path`. Powód: `SHAPE.md`, Struktura i Testy.
- `standard_config.md`: D-4.

## Zakres zmian

### Krok 1. Próbny projekt

Wejście: wersje z `SHAPE.md`, D-5 i D-18. Wyjście: wpis w `REVIEW.md` z wynikiem każdego sprawdzenia, wersjami i datą.

Projekt powstaje w katalogu tymczasowym sesji, poza repozytorium, z `NUXT_TELEMETRY_DISABLED=1`. Ma najmniejszy kod, który pozwala coś sprawdzić: `app.vue`, stronę z formularzem, magazyn sesji, klienta HTTP, `error.vue`, schemat i po jednym teście na rodzaj. Gwiazdką oznaczam pięć założeń z `SHAPE.md`.

- P-1. `npm install`, a potem `npm ci` od zera. Potwierdzone, gdy obie komendy przechodzą bez `--legacy-peer-deps`, a `npm ls @testing-library/dom` pokazuje jedną wersję. Przy dwóch dokument przypina `@testing-library/dom` 9.3.4 jako zależność deweloperską i P-9 idzie jeszcze raz.
- P-2\*. `npx eslint .` i `npx prettier --check .`. Potwierdzone, gdy lint przechodzi bez ostrzeżenia o wersji TypeScriptu, a po wstawieniu nieużywanej zmiennej, funkcji o złożoności 11 i komentarza `eslint-disable` zgłasza każde z nich. `npx eslint-config-prettier` nie znajduje reguł, które się kłócą.
- P-3\*. `npx nuxt typecheck`. Potwierdzone, gdy przechodzi, a po wstawieniu błędu typu zgłasza go w pliku `.vue`, w `test/unit`, `test/nuxt`, `test/integration` i `test/happy-path`.
- P-4\*. Osobny przebieg ESLint z `eslint-plugin-security` i `vue/no-v-html`. Potwierdzone, gdy zgłasza `eval` z wyrażeniem w `.ts` i w `<script setup>` oraz `v-html` w szablonie, a bez nich przechodzi.
- P-5. `npx nuxt build` bez zmiennej z adresem. Potwierdzone, gdy build się udaje.
- P-6\*. Start zbudowanego serwera z adresem i pobranie `/`. Potwierdzone, gdy HTML zawiera adres, a po restarcie z innym adresem, bez budowania, zawiera nowy.
- P-7\*. Start bez zmiennej, start z pustą zmienną i `nuxt dev` bez zmiennej. Potwierdzone, gdy bez zmiennej serwer kończy się błędem, który ją nazywa. Zachowanie dwóch pozostałych trafia do `REVIEW.md`, bo dokument ma je podać.
- P-8\*. Pobranie nieznanego adresu ze zbudowanego serwera i otwarcie go w przeglądarce. Status HTTP trafia do `REVIEW.md`. Potwierdzone, gdy przeglądarka pokazuje `error.vue`.
- P-9. `npx vitest run --project unit` i `--project nuxt`. Potwierdzone, gdy test strony wypełnia formularz przez Testing Library, dostaje podstawioną odpowiedź i adres API z konfiguracji testu, bez pliku środowiskowego. Pusty projekt testowy kończy się błędem.
- P-10. `createApiClient` w środowisku `node` z lokalnym serwerem, który odpowiada 400, 401, 500 albo wcale. Potwierdzone, gdy klient rozróżnia te sytuacje, kończy po limicie czasu i wysyła każde żądanie raz.
- P-11. `npx knip --dependencies` i `npx knip --production` z plikami i eksportami, po `nuxt prepare`. Potwierdzone, gdy zgłasza celowo nieużywaną paczkę i funkcję, także używaną tylko w teście, a nie zgłasza funkcji importowanej automatycznie.
- P-12. `npm audit`. Wynik trafia do `REVIEW.md`. Podatność bez poprawionej wersji wraca do mnie (`standard_security.md`, Skany).
- P-13. Schematy Zoda i schemy backendu FastAPI na tych samych wartościach: adresy z tabeli w `SHAPE.md`, adres ze znakiem `!`, emaile długości 254 i 255, hasła długości 7, 8, 128 i 129 oraz hasło z 4 emoji. Rozjazdy trafiają do dokumentu jako znane.
- P-14. `nuxt dev --dotenv .env.local --port 3100`. Potwierdzone, gdy strona działa na tym porcie i ma adres z pliku.
- P-15. `npm ci`, build i start w `node:26-trixie-slim` jako użytkownik `node`. Potwierdzone, gdy host dostaje stronę, a sprawdzenie stanu wywołane samym `node` kończy się kodem 0. Wymaga Dockera.

Założenie, którego przebieg nie potwierdził, nie trafia do dokumentu. Jeśli obala decyzję moją albo z planu, agent pyta mnie przed krokiem 5.

### Krok 2. Manifest

`template_packs/frontend_nuxt/manifest.yaml`: `framework.version` z `4.6.2` na `4.7.1`, `language.version` z `7.0` na `6.0.3`. Reszta bez zmian.

### Krok 3. Adres backendu

- `template_packs/frontend_nuxt/template/frontend/.env.example`: nowy, pusty plik.
- `template_packs/frontend_nuxt/template/frontend/.env.local.example`: nowy plik z linią `NUXT_PUBLIC_API_BASE_URL=http://localhost:{{BACKEND_PORT}}`.
- `template_packs/frontend_nuxt/contributions/docker-compose.yml`: w `env_file` usługi `frontend` dochodzi `frontend/.env.local`, jako drugi, żeby wygrywał z `.env` (F-6).
- `template_packs/frontend_nuxt/template/frontend/.gitkeep`: usunięty.

### Krok 4. Przebieg generatora

Wejście: konfiguracja z packami `frontend_nuxt` i `backend_fastapi_sqlite`, portami 3100 i 18000 i katalogiem docelowym w katalogu tymczasowym. Wyjście: wygenerowany projekt i wynik sprawdzeń z K-7 w `REVIEW.md`.

### Krok 5. Dokument

`template_packs/frontend_nuxt/standard_nuxt.md`. Wejście: `SHAPE.md`, `## Decyzje` z tego planu i wyniki kroku 1. Sekcje:

1. Po co ten dokument: kto i kiedy go czyta oraz kiedy się go zmienia (W-10).
2. Zakres i granice: co opisują specyfikacja i standardy, z odesłaniem, oraz co należy do README części.
3. Odstępstwa od standardów: lista z sekcji Decyzje.
4. Gdzie jest co: 11 pozycji z `2-specyfikacja.md` rozdz. 9.1 i sekcja, która każdą opisuje (W-2).
5. Wersje: narzędzie, wersja i rola, oraz reguła, że przed implementacją sprawdza się je ponownie.
6. Komendy: cel makefile i polecenie, które go wykonuje. Cele z `standard_code_quality.md`, do tego `run`, `test-integration` i `happy-path`.
7. Struktura: katalogi i podział decyzji na pliki.
8. Konfiguracja i start: adres API, `make run`, brak zmiennej, `NODE_ENV`, telemetria.
9. Klient HTTP: `createApiClient`, trzy rodzaje błędów, limit 10 sekund, brak ponawiania, D-12.
10. Sesja: sytuacja, co widzi użytkownik i co dzieje się z tokenem (W-3). Ryzyko tokena w `sessionStorage`.
11. Strony: adresy, strażnicy, layouty, powrót po zalogowaniu, 404.
12. Formularze: schematy, moment sprawdzania, puste `username`, blokada przycisku, znane rozjazdy z backendem.
13. Komunikaty: tabela z `SHAPE.md`.
14. Wygląd: Tailwind i granica pierwszej wersji.
15. Testy: rodzaj, katalog, komenda, co sprawdza i czego nie wykryje (W-6), adresy w sieci kontenerów, atrapy, dane testowe.
16. Kontener: obraz, użytkownik, healthcheck, usługa `frontend-test`.
17. Nowa funkcja na przykładzie `notes` (W-5).
18. Źródła: twierdzenie o narzędziu i strona dokumentacji albo numer sprawdzenia z datą i wersją (W-7).
19. Checklista.

Podział decyzji na pliki w sekcji 7:

| Decyzja                             | Plik                                               |
| ----------------------------------- | -------------------------------------------------- |
| żądania do API                      | `app/utils/apiClient.ts`, `app/plugins/api.ts`     |
| błąd API na komunikat               | `app/utils/apiErrorMessage.ts`                     |
| kto jest zalogowany                 | `app/stores/session.ts`                            |
| wejście na stronę                   | `app/middleware/authenticated.ts`, `guest.ts`      |
| pobranie użytkownika, ponowna próba | `app/layouts/default.vue`                          |
| wygląd stron bez logowania          | `app/layouts/public.vue`                           |
| reguły pól                          | `app/schemas/auth.ts`                              |
| kształty z API                      | `app/types/user.ts`                                |
| strony                              | `app/pages/index.vue`, `login.vue`, `register.vue` |
| 404 i nieprzewidziany błąd          | `app/error.vue`                                    |
| odczyt środowiska                   | `nuxt.config.ts`                                   |
| podstawione odpowiedzi API          | `test/fixtures/apiResponses.ts`                    |

### Krok 6. Mapa standardów

`docs/standards/README.md`:

- sekcja Granice nierozstrzygnięte: znikają punkty o wersji TypeScriptu i o testach integracyjnych, zostaje punkt o dokumentowaniu promptów,
- sekcja Standard nie zależy od packa: dochodzi reguła, że standard konkretnego packa leży w jego katalogu, obok manifestu, a agent pracujący nad tym packiem stosuje go razem ze standardami z mapy. Punkt o mechanizmach i pułapkach frameworka wskazuje dziś tylko plan packa i README części, więc dostaje też ten standard,
- tabela Co otworzyć przed zadaniem: dochodzi wiersz Praca nad konkretnym packiem, który odsyła do standardu w katalogu tego packa.

### Krok 7. Zmiany po mojej stronie

`plans_finished/nuxt_template_pack_requirements/AUTHOR_CHANGES.md`. Każda pozycja ma miejsce, gotowe zdanie albo opis i powód (W-14).

| Miejsce                                    | Czego dotyczy                               | Skąd           |
| ------------------------------------------ | ------------------------------------------- | -------------- |
| `4-architektura.md` rozdz. 13.7.2          | port 8000 w kontenerze każdego backendu     | `SHAPE.md`     |
| `4-architektura.md` rozdz. 13.4            | cel `test-integration` w packu frontendu    | `SHAPE.md`     |
| `4-architektura.md` rozdz. 15              | miejsce tych testów w weryfikacji           | `SHAPE.md`     |
| `3-kryteria-akceptacyjne.md` KA-EXT-05     | cel `test-integration` w wymaganiach        | `SHAPE.md`     |
| `generator/settings/readme.py`             | wiersz z komendą w zakończeniu README       | `SHAPE.md`     |
| `generator/pipeline/pipeline.py`, krok 10  | uruchomienie `make test-integration`        | `SHAPE.md`     |
| `4-architektura.md` rozdz. 2.20, 3.1 i 7.2 | listy testów w weryfikacji i nazwa kroku 10 | przegląd planu |
| `4-architektura.md` rozdz. 14.3            | opis zakończenia README                     | przegląd planu |
| `3-kryteria-akceptacyjne.md` KA-TEST-05    | komendy testów opisane w README             | przegląd planu |

Pozycje z przeglądu planu nie są wymienione w `SHAPE.md`. Bez nich dokumenty mówiłyby w jednym miejscu o testach integracyjnych, a w drugim nie.

### Krok 8. Sprawdzenie dokumentu

- Porównanie decyzji z `SHAPE.md`, sekcja Wymagania funkcjonalne, z dokumentem, punkt po punkcie. Wynik jako lista w `REVIEW.md`.
- Świeży agent tylko do odczytu odpowiada na pytania z `QUESTIONS.md`. Niezaliczona odpowiedź oznacza poprawkę dokumentu i ponowne zadanie tego pytania nowemu agentowi.

### Krok 9. Sprzątanie

Agent zatrzymuje procesy próbnego projektu po identyfikatorach. `node_modules`, `.nuxt` i `.output` kasuje w całości, a pozostałe pliki pojedynczo, bo na więcej nie pozwala hook (F-12). Tak samo znikają projekt z kroku 4 i obraz z P-15.

## Kolejność wdrożenia

1. Stan bazowy: `git status` i testy generatora.
2. Krok 1 bez P-15, potem P-15.
3. Pytania do mnie, jeśli przebieg coś obalił.
4. Kroki 2, 3 i 4.
5. Kroki 5 i 6.
6. Krok 7.
7. Krok 8, potem review skillem `thesis-dod-review`.
8. Krok 9 i `PROMPTS.md`.

Kroki dla mnie:

- włączyć Docker Desktop przed P-15 i krokiem 4,
- wprowadzić zmiany z `AUTHOR_CHANGES.md`,
- przejrzeć `PROMPTS.md` i zrobić commit.

## Definition of Done

- K-1. Lista z kroku 8 w `REVIEW.md`, w której każda decyzja z `SHAPE.md` ma sekcję dokumentu.
- K-2. Sekcja 4 dokumentu ma 11 wierszy, a każdy prowadzi do istniejącej sekcji.
- K-3. Wszystkie 15 pytań z `QUESTIONS.md` zaliczone przez świeżego agenta.
- K-4. P-1, P-2, P-3 i P-5 zielone, z wersjami jak w sekcji 5 dokumentu.
- K-5. P-2, P-3, P-4, P-6, P-7 i P-8 mają w `REVIEW.md` wynik, wersje i datę.
- K-6. Checklisty `standard_documentation.md` i `standard_formatting.md`, przegląd sprzeczności z dokumentami fazy 1 i lista odstępstw w dokumencie. Pierwsza komenda przechodzi, a druga niczego nie wypisuje:

```text
npx --no-install prettier --check --ignore-path .gitignore "template_packs/frontend_nuxt/**/*.md"
```

```text
git grep -nIP --untracked "[\x{2010}-\x{2027}\x{2190}-\x{21FF}\x{2212}\x{2215}\x{00D7}\x{00B7}\x{02BC}\x{037E}\x{0400}-\x{04FF}\x{2600}-\x{27BF}\x{1F300}-\x{1FAFF}]" -- template_packs/frontend_nuxt docs/standards plans
```

- K-7. Przebieg z kroku 4 kończy się bez błędu. W wygenerowanym projekcie `frontend/.env.local` i `frontend/.env.local.example` mają `NUXT_PUBLIC_API_BASE_URL=http://localhost:18000`, w `frontend/` nie ma `{{`, `standard_nuxt.md` ani `.gitkeep`, a `docker compose config` kończy się kodem 0 i pokazuje tę zmienną w usłudze `frontend`.
- K-8. `venv/Scripts/python -m pytest` przechodzi, a `git status` nie pokazuje zmian w `tests/`.
- K-9. `AUTHOR_CHANGES.md` ma wszystkie pozycje z tabeli w kroku 7, a `git status` nie pokazuje zmian agenta w `generator/`, `contracts/` i `docs/phase-1-docs/`.
- K-10. W `template_packs/frontend_nuxt/` są tylko `manifest.yaml`, `standard_nuxt.md`, `contributions/docker-compose.yml` i dwa pliki `.example`. Katalogu próbnego projektu nie ma.
- K-11. `git diff docs/standards` pokazuje tylko zmiany z kroku 6. `make lint` w katalogu głównym przechodzi.

## Ryzyka

- P-6 może się nie potwierdzić. Na adresie w HTML opiera się część testu happy path, więc wtedy potrzebna jest moja nowa decyzja.
- P-12 może pokazać podatność w którejś z przypiętych wersji. Zmiana wersji unieważnia sprawdzenia, które jej dotyczą, więc idą jeszcze raz.
- Przy `make run` z plikiem bez zmiennej aplikacja wstaje ze złym adresem i zostaje tylko ostrzeżenie w terminalu (D-4).
- Walidacja frontendu i backendu nie jest identyczna. Dokument wymienia znane rozjazdy, a resztę łapie komunikat o odrzuconych danych.
- Wersje są z 2026-12-15. Im później ruszy implementacja packa, tym więcej z nich trzeba będzie sprawdzić ponownie.
- Gdy przed krokiem 4 generator zacznie budować obrazy, pełny przebieg się nie uda, bo pack nie ma `Dockerfile`. Wtedy skrypt wykonuje tylko kroki 1-4, a K-7 sprawdza się na plikach w stagingu.
- Próbny projekt pobiera paczki z npm i uruchamia ich skrypty instalacyjne na moim komputerze.

## Otwarte pytania

Brak.

## Pliki uzupełniające

- `QUESTIONS.md`: pytania i oczekiwane odpowiedzi do K-3.
- `AUTHOR_CHANGES.md`: powstaje w kroku 7.
