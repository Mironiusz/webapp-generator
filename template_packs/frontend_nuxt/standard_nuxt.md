# Standard implementacji packa Nuxta

Stan dokumentu: 2026-12-19

## 1. Po co ten dokument

Mówi, z czego zbudowany jest pack `frontend_nuxt`, jak jest ułożony i jak aplikacja zachowuje się w sytuacjach, których specyfikacja nie opisuje. Czyta go agent, który pracuje nad tym packiem, i ja, gdy oceniam jego pracę.

Każda inicjatywa przy tym packu zaczyna od tego dokumentu. Gdy zmienia regułę, poprawia też ten plik, więc reguły w nim są zawsze aktualne.

## 2. Zakres i granice

Tego dokument nie powtarza:

- co ma powstać, kontrakt API i reguły pól - to `2-specyfikacja.md` rozdz. 9.1, 10 i 13,
- kiedy pack jest gotowy - to `3-kryteria-akceptacyjne.md`,
- manifest, contributions i pliki środowiskowe - to `4-architektura.md` rozdz. 13 i 14,
- reguły wspólne dla wszystkich packów - to `docs/standards/`, od mapy w `README.md`.

Przy rozbieżności obowiązuje kolejność źródeł z mapy standardów. Ten dokument doprecyzowuje standardy dla jednego packa, a odstępuje od nich tylko w miejscach z sekcji 3.

Plik leży obok `manifest.yaml`, więc nie trafia do wygenerowanego projektu. Zasady dla właściciela projektu wypisuje README części, własnymi słowami i bez odsyłania tutaj (`standard_documentation.md`).

## 3. Odstępstwa od standardów

- `standard_architecture.md`, Biblioteki. Pack ma Pinię i Zoda, choć tak mała aplikacja obyłaby się bez nich. Ma być bazą, którą da się rozwinąć do dużego projektu, więc używa technologii znanych z dużych projektów.
- `standard_architecture.md`, Układ katalogów bierze się z frameworka. Katalogów `app/schemas/`, `app/types/`, `test/integration/` i `test/happy-path/` nie ma w konwencji Nuxta. Schematy i kształty z API potrzebują stałego miejsca, a rodzaj testu ma być widać po katalogu.
- `standard_config.md`, Błędna konfiguracja zatrzymuje start. `make run` z `.env.local` bez adresu API tylko ostrzega, a pusta albo źle wpisana wartość przechodzi także w zbudowanym serwerze. Nuxt sprawdza przy starcie obecność i typ wartości, a nie jej treść. Pack zostaje przy natywnym mechanizmie i nie dokłada własnego.
- `standard_config.md`, Odczyt w jednym miejscu. `make run` czyta tylko `.env.local`, a kontener także `.env`. Ten drugi jest we frontendzie pusty i taki zostaje, bo kod działa w przeglądarce, więc sekret przestałby być sekretem.
- `standard_tests.md`, Co sprawdza test. Walidacja emaila nie daje tego samego wyniku w obu częściach, bo formularz używa domyślnej reguły Zoda, a backend swojej biblioteki. Różnice wymienia sekcja 12. Konto z bardzo nietypowym adresem, założone z pominięciem formularza, nie zaloguje się na stronie.
- `standard_security.md`, Skany. `make security` nie szuka sekretów wpisanych w kod, bo `eslint-plugin-security` tego nie robi. Frontend nie ma żadnego sekretu, a lista `required_envs` w manifeście jest pusta.

## 4. Gdzie jest co

Pozycje z `2-specyfikacja.md` rozdz. 9.1:

| Pozycja                 | Sekcja                         |
| ----------------------- | ------------------------------ |
| routing                 | 11. Strony                     |
| strona logowania        | 11. Strony, 12. Formularze     |
| strona rejestracji      | 11. Strony, 12. Formularze     |
| strona aplikacji        | 11. Strony                     |
| strona 404              | 11. Strony                     |
| klient HTTP do backendu | 9. Klient HTTP                 |
| obsługa tokena JWT      | 10. Sesja                      |
| obsługa błędu logowania | 9. Klient HTTP, 13. Komunikaty |
| testy jednostkowe       | 15. Testy                      |
| testy integracyjne      | 15. Testy                      |
| test happy path         | 15. Testy                      |

## 5. Wersje

Aplikacja:

| Paczka              | Wersja | Rola                               |
| ------------------- | ------ | ---------------------------------- |
| `nuxt`              | 4.7.1  | framework                          |
| `vue`               | 3.5.48 | komponenty                         |
| `vue-router`        | 5.7.6  | routing Nuxta                      |
| `pinia`             | 4.1.1  | wspólny stan                       |
| `@pinia/nuxt`       | 1.0.4  | podpięcie Pinii do Nuxta           |
| `zod`               | 4.6.7  | schematy formularzy i konfiguracji |
| `ofetch`            | 1.5.1  | żądania HTTP                       |
| `tailwindcss`       | 4.3.5  | style                              |
| `@tailwindcss/vite` | 4.3.5  | podpięcie Tailwinda do Vite        |

Narzędzia deweloperskie:

| Paczka                        | Wersja  | Rola                                |
| ----------------------------- | ------- | ----------------------------------- |
| `typescript`                  | 6.0.3   | język                               |
| `vue-tsc`                     | 3.4.3   | typy w plikach `.vue`               |
| `eslint`                      | 10.17.0 | linter                              |
| `@nuxt/eslint`                | 1.17.0  | konfiguracja lintera dla Nuxta      |
| `eslint-config-prettier`      | 10.2.0  | wyłącza reguły kolidujące           |
| `eslint-plugin-security`      | 4.2.1   | skan bezpieczeństwa                 |
| `prettier`                    | 3.10.3  | formatowanie                        |
| `prettier-plugin-tailwindcss` | 0.8.1   | kolejność klas Tailwinda            |
| `knip`                        | 6.56.2  | zależności i martwy kod             |
| `vitest`                      | 5.1.2   | testy                               |
| `@nuxt/test-utils`            | 4.5.0   | środowisko Nuxta w testach          |
| `happy-dom`                   | 21.0.4  | DOM w testach                       |
| `@testing-library/vue`        | 8.1.0   | testy stron                         |
| `@testing-library/user-event` | 14.6.15 | pisanie i klikanie w testach        |
| `@testing-library/dom`        | 9.3.4   | przypina jedną wersję dla obu wyżej |
| `@vue/test-utils`             | 2.6.0   | używa jej `@nuxt/test-utils`        |

Reguły:

- Paczki instaluje npm, a `package-lock.json` jest częścią packa. Wersje w `package.json` są dokładne, bez zakresów.
- TypeScript zostaje w wersji 6. Siódemki nie obsługuje `vue-tsc`, a parser lintera wspiera wersje poniżej 6.1.
- Obraz stoi na Node.js 26. Komendy na hoście działają na każdej wersji, którą wspiera Nuxt, czyli `^22.22.3 || ^24.15.0 || >=26.0.0`. Ten zakres stoi w polu `engines`.
- `framework.version` i `language.version` w manifeście są takie same jak w tabelach.
- Pole `overrides` wymusza poprawione wersje paczek pośrednich, w których `npm audit` znajduje podatności, a `npm audit fix` ich nie usuwa. Wpis znika, gdy paczka nadrzędna sama podniesie wersję.

```json
"overrides": {
  "@mapbox/node-pre-gyp": { "tar": "8.1.8" },
  "js-beautify": { "editorconfig": "4.0.3", "glob": "14.0.9" },
  "readdir-glob": "4.0.0"
}
```

Wersje są z dnia podanego na górze dokumentu. Inicjatywa, która pisze kod packa, najpierw sprawdza, czy nie ma nowszych, i odpala `npm audit`. Podniesiona wersja wymaga mojej zgody i ponownych sprawdzeń z sekcji 18, które jej dotyczą.

## 6. Komendy

Cele makefile i ich znaczenie opisuje `standard_code_quality.md`. W tym packu wykonują je:

| Cel                | Polecenie                                                           |
| ------------------ | ------------------------------------------------------------------- |
| `install`          | `npm ci`                                                            |
| `prepare`          | `npx nuxt prepare`                                                  |
| `lint`             | `npx eslint . --max-warnings 0` i `npx prettier --check .`          |
| `format`           | `npx eslint . --fix` i `npx prettier --write .`                     |
| `typecheck`        | `npx nuxt typecheck`                                                |
| `deps`             | `npx knip --dependencies`                                           |
| `deadcode`         | `npx knip --production --include files,exports,types`               |
| `security`         | `npx eslint . --config eslint.security.config.mjs --max-warnings 0` |
| `audit`            | `npm audit`                                                         |
| `test`             | usługa `frontend-test`, testy `unit` i `nuxt`                       |
| `test-integration` | usługa `frontend-test`, `npx vitest run --project integration`      |
| `happy-path`       | usługa `frontend-test`, `npx vitest run --project happy-path`       |
| `run`              | `npx nuxt dev --dotenv .env.local --port $(FRONTEND_PORT)`          |

- `lint`, `format`, `deps`, `deadcode` i `security` zależą od celu `prepare`, bo czytają pliki z `.nuxt/`. Bez nich Knip zgłasza jako nieużywane wszystko, co Nuxt importuje sam.
- `nuxt typecheck` wymaga w katalogu części pliku `tsconfig.json`, który odwołuje się do czterech plików z `.nuxt/`: `tsconfig.app.json`, `tsconfig.server.json`, `tsconfig.shared.json` i `tsconfig.node.json`.
- `test-integration` i `happy-path` nie należą do `full-check`, bo wymagają działającego projektu i zakładają w nim konta.
- Cele z testami mają w makefile te same zmienne co pack FastAPI: `COMPOSE ?= docker compose -f ../docker-compose.yml` i `TEST_RUN`, czyli `$(COMPOSE) run --rm --build` z usługą `frontend-test`. Nazwy projektu Docker Compose nie ustawiają (`4-architektura.md` rozdz. 13.4).
- `COLOR_ARGS` dodaje do `TEST_RUN` zmienną `NO_COLOR`, gdy `make` nie pisze na terminal. Vitest sam tego nie sprawdza, więc bez niej log generatora miałby kody kolorów.
- Katalog części ma też deweloperski `docker-compose.yml` (`4-architektura.md` rozdz. 13.2) z usługami `frontend` i `frontend-test`. Dzięki niemu `make test COMPOSE="docker compose"` i `make full-check COMPOSE="docker compose"` działają w packu bez generatora.
- `test-integration`, `happy-path` i `run` potrzebują backendu i głównego `.env`. Agent sprawdza je na projekcie wygenerowanym poza repozytorium.

### Linter

`eslint.config.mjs` bierze konfigurację z modułu `@nuxt/eslint` i dokłada `eslint-config-prettier`. Reguły wymagane przez `standard_code_quality.md` to `complexity` z progiem 10, `jsdoc/require-jsdoc` dla nazwanych funkcji, klas i metod oraz `noInlineConfig`.

- Wtyczka z regułą docstringów ładuje się dopiero z opcją `eslint: { config: { tooling: true } }` w `nuxt.config.ts`.
- Przy `noInlineConfig` komentarz `eslint-disable` daje tylko ostrzeżenie. Błędem robi go dopiero `--max-warnings 0`.
- Reguła docstringów ma `enableFixer: false`. Bez tego `make format` wstawia pusty docstring i lint jest zielony, choć opisu nadal nie ma.

### Skan bezpieczeństwa

Osobny plik `eslint.security.config.mjs` zostawia z konfiguracji Nuxta same parsery i listę pomijanych plików, a z reguł ma tylko `eslint-plugin-security` i zakaz `v-html`:

```js
export default withNuxt().onResolved((configs) => [
  ...configs.map(withoutRules),
  security.configs.recommended,
  { name: "frontend/security", linterOptions: { noInlineConfig: true }, rules: { "vue/no-v-html": "error" } },
]);
```

Funkcja `withoutRules` usuwa z każdej konfiguracji klucz `rules`. Pusty obiekt w jego miejscu psuje listę pomijanych plików, a kasowanie reguł po dołożeniu własnych daje skan, który zawsze jest zielony.

Fałszywy alarm trafia do tego pliku jako osobny obiekt konfiguracji, z powodem w polu `name`. Komentarzy wyłączających regułę w kodzie nie ma. Wyjątek jest poluzowaniem konfiguracji, więc wymaga wpisu w planie albo pytania do mnie (`standard_code_quality.md`).

```js
{ name: "fałszywy alarm: <powód>", files: ["<plik>"], rules: { "security/<reguła>": "off" } }
```

Skan zgłasza każdy odczyt `obiekt[zmienna]`. Wybór po kluczu z danych robi więc `Map` albo `switch`, także w testach, i wyjątki nie są potrzebne.

### Formatowanie i Knip

- `.prettierrc` ustawia LF, 200 znaków, wtyczkę `prettier-plugin-tailwindcss` i ścieżkę do pliku CSS w `tailwindStylesheet`. Reszta to domyślny styl Prettiera.
- `knip.json` wskazuje obie konfiguracje ESLint i pomija `vue-tsc`, bo uruchamia go `nuxt typecheck`, a żaden plik go nie importuje.
- Wzorzec `!test/**!` w `knip.json` wyłącza testy tylko ze skanu martwego kodu. Bez niego `deadcode` zgłasza wspólne pliki testów jako nieużywane, a `deps` czyta je nadal.
- `.nuxtrc` zapisuje sam Nuxt, gdy coś pierwszy raz wczyta `vitest.config.ts`. Jest częścią packa, bo inaczej pojawiałby się w projekcie po pierwszych testach.
- `.gitignore` części ma `node_modules/`, `.nuxt/`, `.output/`, `.env` i `.env.local`.
- `.gitattributes` części wymusza LF, tak samo jak w packu FastAPI.

## 7. Struktura

```text
frontend/
  app/
    app.vue
    error.vue
    assets/css/main.css
    components/
    composables/
    layouts/
    middleware/
    pages/
    plugins/
    schemas/
    stores/
    types/
    utils/
  test/
    fixtures/
    unit/
    nuxt/
    integration/
    happy-path/
  nuxt.config.ts
```

To domyślny podział Nuxta 4 z katalogami dołożonymi w sekcji 3. Katalog powstaje razem z pierwszym plikiem, który w nim leży. Nowa funkcja dokłada po pliku w istniejących katalogach i nie ma własnego drzewa.

Każda decyzja zapada w jednym pliku, a pozostałe go wołają:

| Decyzja                                          | Plik                                                     |
| ------------------------------------------------ | -------------------------------------------------------- |
| żądania do API                                   | `app/utils/apiClient.ts`, `app/plugins/api.ts`           |
| błąd API na komunikat                            | `app/utils/apiErrorMessage.ts`                           |
| kto jest zalogowany                              | `app/stores/session.ts`                                  |
| wejście na stronę                                | `app/middleware/authenticated.ts`, `guest.ts`            |
| adres powrotu po zalogowaniu                     | `app/utils/redirectPath.ts`                              |
| pobranie użytkownika, ponowna próba, wylogowanie | `app/layouts/default.vue`                                |
| wygląd stron bez logowania                       | `app/layouts/public.vue`                                 |
| przebieg formularza                              | `app/composables/useForm.ts`                             |
| wygląd pola                                      | `app/components/FormField.vue`, `PasswordField.vue`      |
| reguły pól                                       | `app/schemas/auth.ts`                                    |
| kształty z API                                   | `app/types/user.ts`                                      |
| strony                                           | `app/pages/index.vue`, `login.vue`, `register.vue`       |
| tytuł karty przeglądarki                         | szablon w `nuxt.config.ts`, tytuł strony przez `useHead` |
| 404 i nieprzewidziany błąd                       | `app/error.vue`                                          |
| odczyt środowiska                                | `nuxt.config.ts`                                         |
| podstawione odpowiedzi z kontraktu               | `test/fixtures/apiResponses.ts`                          |
| start aplikacji w testach stron                  | `test/fixtures/renderApp.ts`                             |
| klient HTTP w testach                            | `test/fixtures/apiClient.ts`                             |
| adresy działającego projektu i dane nowego konta | `test/fixtures/runningProject.ts`                        |

- Wspólny stan trzyma Pinia. Magazyny mają styl setup, taki sam jak komponenty.
- Pliki w `app/utils/` i `app/schemas/` importują wszystko jawnie, bo działają też w testach poza Nuxtem. Reszta kodu w `app/` korzysta z automatycznych importów.

## 8. Konfiguracja i start

Frontend ma jedną zmienną, `NUXT_PUBLIC_API_BASE_URL`. To adres backendu widziany z przeglądarki, z portem hosta i bez ścieżki, bo kontrakt podaje pełne ścieżki. Stoi w `.env.local.example`, a `.env.example` jest pusty:

```text
NUXT_PUBLIC_API_BASE_URL=http://localhost:{{BACKEND_PORT}}
```

Czyta ją tylko `nuxt.config.ts`, a reszta kodu bierze wartość z `useRuntimeConfig().public.apiBaseUrl`:

```ts
export default defineNuxtConfig({
  ssr: false,
  runtimeConfig: { public: { apiBaseUrl: z.string() } },
});
```

Aplikacja działa tylko w przeglądarce (SPA). Mimo to projekt serwuje serwer Node z `nuxt build`, a nie pliki statyczne. Serwer wstawia adres API do strony przy starcie, więc po zmianie portu obrazu nie trzeba budować. Kontener musi jednak powstać od nowa, przez `docker compose up -d`, bo `docker compose restart` zostawia w nim poprzednie wartości z `env_file`.

| Sytuacja                               | Co się dzieje                                                         |
| -------------------------------------- | --------------------------------------------------------------------- |
| kontener bez zmiennej                  | serwer kończy się kodem 1, a błąd `NUXT_E8014` podaje jej nazwę       |
| `make run` bez pliku `.env.local`      | make kończy się błędem, zanim ruszy Nuxt                              |
| `make run` z plikiem, ale bez zmiennej | Nuxt wstaje i ostrzega, a każda strona odpowiada 500 z nazwą zmiennej |
| zmienna jest pusta                     | serwer wstaje, a żądania do API trafiają do samego frontendu          |
| `nuxt build` bez zmiennej              | build się udaje i zostawia ostrzeżenie                                |

Przy pustej zmiennej frontend odpowiada na żądania do API statusem 200 i stroną HTML, więc aplikacja bierze je za udane: rejestracja pokazuje, że konto powstało, a logowanie wraca na formularz bez komunikatu. Generator zawsze wpisuje adres, więc pusta wartość oznacza ręczną zmianę w `.env.local`.

### `make run`

```make
-include ../.env

run: .env.local ../.env
	npx nuxt dev --dotenv .env.local --port $(FRONTEND_PORT)
```

- Port pochodzi z głównego `.env` projektu, bo backend wpuszcza przez CORS tylko ten adres. Brak któregoś z plików zatrzymuje `run`, a pozostałe cele działają bez nich.
- Przed `make run` trzeba zatrzymać kontener frontendu: `docker compose stop frontend`. Na zajętym porcie Nuxt przechodzi na inny, którego CORS nie wpuszcza, albo wstaje obok kontenera i pod `localhost` nie wiadomo, kto odpowie.

Zbudowany serwer ma `NODE_ENV=production`. Telemetrię wyłącza `NUXT_TELEMETRY_DISABLED=1` w etapie `dependencies`, z którego korzystają testy i budowanie. Zbudowany serwer nie ma kodu telemetrii, więc etap `runtime` tej zmiennej nie ustawia.

## 9. Klient HTTP

`app/utils/apiClient.ts` ma funkcję `createApiClient({ baseUrl, timeoutMs, getToken, onSessionEnd })`, która zwraca funkcję do wysyłania żądań. Ten sam klient działa w aplikacji i w testach. W aplikacji tworzy go wtyczka `app/plugins/api.ts` i podaje jako `$api`.

Każde nieudane żądanie kończy się wyjątkiem `ApiError` z polem `kind`:

| `kind`        | Kiedy                                        | Co jeszcze ma błąd  |
| ------------- | -------------------------------------------- | ------------------- |
| `contract`    | status poniżej 500 i tekst w polu `detail`   | `status` i `detail` |
| `server`      | każda inna odpowiedź z błędem                | `status`            |
| `no-response` | wyłączony backend, zerwane połączenie, limit | nic                 |

- Żądanie ma limit 10 sekund, razem z czytaniem body. Ustawia go `AbortSignal.timeout`, bo opcja `timeout` z `ofetch` działa tylko do nadejścia nagłówków, a potem strona mogłaby czekać bez końca.
- `ofetch` domyślnie ponawia odczyty, dlatego klient ustawia `retry: 0`. Ponawia tylko użytkownik, przyciskiem.
- Odpowiedź bez nagłówka CORS przeglądarka ukrywa przed aplikacją, więc klient zgłasza `no-response`, a nie `server`. Dotyczy to też błędu 500, jeśli backend wysyła go bez tego nagłówka.
- Połączenie zerwane w trakcie czytania body kończy się w `ofetch` błędem innym niż `FetchError`. Klient zamienia na `no-response` każdy błąd bez odpowiedzi, więc strona dostaje zawsze `ApiError`.
- Klient sam dokłada nagłówek `Authorization`, gdy jest token. Strony go nie ustawiają.
- Strona podaje klientowi ścieżkę z kontraktu, nigdy pełny adres. Przy pełnym adresie `ofetch` pomija `baseURL` i token trafia na obcy serwer. Pilnuje tego typ parametru, który wymaga ukośnika na początku.
- Status 401 ma dwa znaczenia, a rozróżnia je klient po tym, czy żądanie miało nagłówek `Authorization`. Z nagłówkiem to wygasła sesja, a bez niego złe dane logowania. Klient nie ma listy chronionych ścieżek.
- Żądanie z nagłówkiem kończy sesję także przy `detail` równym `Inactive user`. Inna odpowiedź 403 jest zwykłym błędem dla strony.
- `ApiError` trzyma pierwotny błąd w polu `source`, a nie w `cause`. `useAsyncData` opakowuje błąd i zachowuje tylko jego `cause`, więc z wypełnionym `cause` rodzaj błędu ginie. `getApiErrorMessage` wyjmuje `ApiError` z opakowania.

Dane do wyświetlenia strona pobiera przez `useAsyncData("<klucz>", () => $api<Typ>("<ścieżka>"), { lazy: true })` i pokazuje trzy stany: ładowanie, błąd z przyciskiem `Spróbuj ponownie` i dane. Cały przykład jest w README części, w sekcji Rozszerzanie.

- Błąd widać tylko wtedy, gdy `pending` jest fałszem. `useAsyncData` trzyma poprzedni błąd do końca nowego żądania, więc bez tego warunku kliknięcie ponownej próby nawet przez 10 sekund niczego nie zmienia na ekranie.
- Strona nie ustawia własnego `getCachedData`. Domyślnie Nuxt usuwa dane razem ze stroną, a z własnym cache następna osoba w tej samej karcie zobaczy dane poprzedniej.

Formularz woła `$api` w funkcji, którą przekazuje do `useForm` (sekcja 12).

## 10. Sesja

Token leży w `sessionStorage` pod kluczem `access_token`. Przeżywa odświeżenie strony, nie widać go w innej karcie i znika razem z nią. Dostęp do niego ma tylko magazyn `app/stores/session.ts`, który trzyma też dane zalogowanego użytkownika, komunikat dla strony logowania i email po rejestracji.

| Sytuacja                                            | Co widzi użytkownik                                      | Token   |
| --------------------------------------------------- | -------------------------------------------------------- | ------- |
| wejście na chronioną stronę bez tokena              | logowanie bez komunikatu                                 | brak    |
| 401 na żądanie z tokenem                            | logowanie z komunikatem o wygasłej sesji                 | znika   |
| 403 `Inactive user` na żądanie z tokenem            | logowanie z komunikatem o nieaktywnym koncie             | znika   |
| 500 albo brak odpowiedzi                            | komunikat i przycisk ponownej próby na tej samej stronie | zostaje |
| złe dane, nieaktywne konto albo błąd przy logowaniu | formularz z komunikatem, gotowy do ponownej próby        | brak    |
| udana rejestracja                                   | logowanie z komunikatem i wpisanym emailem               | brak    |
| wylogowanie                                         | logowanie bez komunikatu                                 | znika   |

- Po wygaśnięciu sesji, po 403 i po wejściu bez tokena użytkownik wraca po zalogowaniu na stronę, z której wypadł.
- Sesję odrzuconą przez backend kończy jedno miejsce, wtyczka `app/plugins/api.ts`: woła `session.end(reason)` i otwiera logowanie. Klient zgłasza odrzucenie tylko wtedy, gdy token z żądania jest nadal bieżący. Bez tego drugie 401, które przyszło po przekierowaniu, ustawia jako adres powrotu samo logowanie, a spóźnione 401 sprzed wylogowania kończy sesję osoby, która zalogowała się po nim w tej samej karcie.
- `session.end()` czyści token i dane użytkownika razem. Inaczej następna osoba w tej samej karcie widzi przez chwilę dane poprzedniej.
- Po rejestracji aplikacja nie loguje użytkownika sama.
- Wylogowanie to przycisk Wyloguj się w pasku layoutu `default`, widoczny na każdej chronionej stronie, także w trakcie ładowania i po błędzie. Woła `session.end()` bez powodu i otwiera `/login`. Nie wysyła żądania, bo kontrakt nie ma takiego endpointu.
- Pobranego użytkownika zapisuje do magazynu `watch` w layoucie `default`, a nie funkcja, która go pobiera. Odpowiedź, która przyszła po wylogowaniu, trafia wtedy do layoutu, którego już nie ma, i nie zostawia w magazynie danych poprzedniej osoby. Layout działa jednak jeszcze przez chwilę, dopóki nie otworzy się `/login`, dlatego `session.setUser()` bez tokena niczego nie zapisuje.
- Komunikat z magazynu stoi na `/login` do wysłania formularza. Wysłanie usuwa go z magazynu przez `session.clearNotice()`, więc nie wraca po przejściu na inną stronę, a jego miejsce zajmuje wynik logowania. `session.start()` czyści w magazynie komunikat i email.
- Awaria backendu nikogo nie wylogowuje.

Ryzyko, które przyjmuję: cudzy skrypt uruchomiony na stronie odczyta token i użyje go gdzie indziej, dopóki token nie wygaśnie. W packu FastAPI to najwyżej 60 minut od logowania. Ogranicza je zakaz `v-html`. Ciasteczko na `localhost` nie byłoby lepsze, bo widzą je aplikacje na wszystkich portach tego hosta.

## 11. Strony

| Adres       | Plik                     | Layout    | Strażnik        |
| ----------- | ------------------------ | --------- | --------------- |
| `/`         | `app/pages/index.vue`    | `default` | `authenticated` |
| `/login`    | `app/pages/login.vue`    | `public`  | `guest`         |
| `/register` | `app/pages/register.vue` | `public`  | `guest`         |
| każdy inny  | `app/error.vue`          | brak      | brak            |

- `/` pokazuje email i nazwę użytkownika, jeśli ją podał.
- Linki między logowaniem a rejestracją nie przenoszą adresu powrotu. Kto przeszedł przez rejestrację, po zalogowaniu ląduje na `/`.
- Ochronę deklaruje strona, jedną linią: `definePageMeta({ middleware: "authenticated" })`. Strażnicy leżą na pierwszym poziomie `app/middleware/`, bo głębiej Nuxt ich nie szuka.
- `authenticated` sprawdza tylko, czy jest token. Bez niego otwiera `/login?redirect=<adres strony>`.
- `guest` przenosi zalogowanego z `/login` i `/register` na `/`.
- `app/layouts/default.vue` pobiera użytkownika z `/api/v1/auth/me`. Do odpowiedzi pokazuje ładowanie, przy błędzie komunikat i przycisk ponownej próby, a stronę dopiero po sukcesie. Strona w tym layoucie ma więc zawsze dane użytkownika w magazynie sesji. W trybie dev Nuxt może przez to wypisać w konsoli `NUXT_E4011`, bo `NuxtPage` pojawia się dopiero po ładowaniu. Zbudowana aplikacja tego sprawdzenia nie ma.
- O dostępie do danych decyduje backend. Strażnik jest tylko wygodą.

Adres powrotu przechodzi przez `getRedirectPath` z `app/utils/redirectPath.ts`. Funkcja przepuszcza ścieżkę w obrębie aplikacji, a każdą inną wartość zamienia na `/`. Sprawdzenie samego ukośnika na początku nie wystarcza, bo `//example.com` i `/\example.com` prowadzą na obcą stronę. Adres trzeba rozwinąć przez `URL` względem umownego adresu bazowego i porównać `origin`. Trzeba też odrzucić ścieżkę, która po rozwinięciu zaczyna się od `//`, bo `/.//example.com` skraca się do adresu obcej strony. Adres bazowy jest stałą, a nie wartością z `window`, bo funkcja działa też w testach w środowisku `node`.

Email i komunikat dla `/login` przechodzą przez magazyn sesji, a nie przez adres strony. Adres zostaje w historii przeglądarki i w logach serwerów HTTP, a danych użytkownika nie może tam być (`standard_logging.md`).

Nieznany adres ma status HTTP 200, bo serwer oddaje tę samą stronę dla każdej ścieżki, a 404 pokazuje dopiero przeglądarka. Test nie może więc sprawdzać strony 404 po statusie.

`error.vue` nie jest stroną: dostaje prop `error` i nie ma `definePageMeta` ani layoutu.

- Status czyta z pola `status`, bo `statusCode` jest w Nuxcie 4.7 przestarzałe.
- Przy 404 pokazuje Nie ma takiej strony. i link Wróć na stronę główną. `NuxtLink` sam czyści błąd i otwiera `/`, bez `clearError`.
- Każdy inny błąd dostaje tekst z sekcji 13, bez treści wyjątku i bez linku, bo tekst każe odświeżyć stronę.

Karta przeglądarki ma tytuł strony i nazwę aplikacji. Szablon `%s %separator %siteName` z `templateParams` stoi w `app.head` w `nuxt.config.ts`, a strona podaje sam tytuł przez `useHead({ title })`. Bez tytułu strony karta ma samą nazwę Aplikacja, także w HTML z serwera i przy nieprzewidzianym błędzie. Zwykły szablon `%s - Aplikacja` dałby w tych miejscach `- Aplikacja`.

| Ekran       | Tytuł                | Teksty                                                                                                          |
| ----------- | -------------------- | --------------------------------------------------------------------------------------------------------------- |
| `/login`    | Logowanie            | Logowanie; Email; Hasło; Pokaż; Zaloguj się; Nie masz konta? Zarejestruj się                                    |
| `/register` | Rejestracja          | Rejestracja; Email; Nazwa użytkownika (opcjonalnie); Hasło; Pokaż; Zarejestruj się; Masz już konto? Zaloguj się |
| pasek       | brak                 | Aplikacja; Wyloguj się                                                                                          |
| `/`         | Twoje konto          | Twoje konto; Email: adres; Nazwa użytkownika: nazwa, tylko jeśli użytkownik ją podał                            |
| 404         | Nie ma takiej strony | Nie ma takiej strony.; Wróć na stronę główną                                                                    |

Przy odsłoniętym haśle przycisk ma tekst Ukryj. Logowanie i rejestracja to wąska karta na środku jasnoszarego tła, w layoucie `public`. Kolory są domyślne z Tailwinda.

Interfejs jest po polsku, a teksty stoją w kodzie, bez biblioteki do tłumaczeń.

## 12. Formularze

- Każdy formularz ma jeden schemat Zoda w `app/schemas/`, a typ danych wynika ze schematu.
- Reguły są z `2-specyfikacja.md` rozdz. 10.1. Logowanie sprawdza email i hasło tak samo jak rejestracja, bo backend odpowiada 400 także przy logowaniu.
- Email sprawdza domyślny `z.email()`. Schemat emaila to `z.string()` z `min` i `max`, a po nim `pipe(z.email())`, bo `pipe` nie sprawdza formatu, gdy wcześniejsza reguła już odrzuciła wartość.
- Pole pokazuje jeden błąd, pierwszy z kolejności: puste, zła długość, zły format.
- Sprawdzenie następuje po wysłaniu. Błędy stoją przy polach, a żądanie nie wychodzi. Poprawienie pola usuwa jego błąd.
- Formularz ma atrybut `novalidate`, żeby przeglądarka nie pokazywała własnych komunikatów przed naszymi.
- Puste `username` nie trafia do żądania, bo backend odrzuca pusty tekst. Schemat zamienia je na `undefined`, a takiego pola nie ma w JSON.
- Przycisk jest zablokowany, dopóki trwa żądanie. Po błędzie formularz zachowuje wpisane wartości i można go wysłać ponownie.

Przebieg formularza trzyma `useForm(schema, send)` z `app/composables/useForm.ts`. Zwraca `fieldErrors`, `formError`, `isSubmitting`, `submit(values)` i `clearFieldError(field)`. Strona podaje schemat, pola i funkcję `send`, która dostaje poprawne dane i robi to, co po sukcesie.

- Błędy pól leżą w `Map`, po pierwszym błędzie każdego pola.
- `useForm` pomija wysłanie, gdy poprzednie jeszcze trwa. Sama blokada przycisku nie chroni przed drugim Enterem, zanim Vue odświeży stronę.
- Błąd z `send` zamienia na komunikat przez `getApiErrorMessage`. Błąd inny niż `ApiError` rzuca potem dalej, bo to błąd w kodzie i ma trafić do konsoli (`standard_logging.md`, Frontend). Użytkownik widzi wtedy tekst o nieprzewidzianym błędzie.
- Na czas kolejnej próby poprzedni komunikat znika. Komunikat z magazynu sesji znika na `/login` przy pierwszym wysłaniu.

Wygląd pola daje `app/components/FormField.vue`: etykieta, pole, błąd i miejsce na przycisk obok pola. Błąd jest połączony z polem przez `aria-describedby`, a pole z błędem ma `aria-invalid`. `PasswordField.vue` to `FormField` z przyciskiem Pokaż, który przełącza typ pola na tekst i z powrotem.

Pola mają `autocomplete`: `email`, `username`, `current-password` na logowaniu i `new-password` na rejestracji.

Reguła ze specyfikacji jest w obu częściach ta sama, ale poprawny adres email każda biblioteka rozumie trochę inaczej. Rozjazdy znane z porównania z packiem FastAPI dotyczą tylko emaila:

| Wartość                                           | Formularz   | Backend   |
| ------------------------------------------------- | ----------- | --------- |
| domeny `.local`, `.test` i `.invalid`             | przepuszcza | odrzuca   |
| znaki spoza ASCII, `!` i `#` przed `@`            | odrzuca     | przyjmuje |
| domena ze znakami spoza ASCII                     | odrzuca     | przyjmuje |
| jednoliterowa końcówka domeny                     | odrzuca     | przyjmuje |
| spacje na brzegach, zapis `Jan <jan@example.com>` | odrzuca     | przyjmuje |

Długości są zgodne po obu stronach każdej granicy, także dla hasła z emoji, bo Zod liczy znaki tak samo jak Python. Odpowiedź 400 po poprawnie wypełnionym formularzu jest więc zwykłą sytuacją i ma własny komunikat.

## 13. Komunikaty

| Sytuacja                 | Komunikat                                                         |
| ------------------------ | ----------------------------------------------------------------- |
| 401 przy logowaniu       | Nieprawidłowy email lub hasło.                                    |
| 403                      | Konto jest nieaktywne.                                            |
| 409                      | Konto z takim emailem lub nazwą użytkownika już istnieje.         |
| 400 mimo sprawdzenia pól | Serwer odrzucił dane. Sprawdź pola formularza i spróbuj ponownie. |
| 500 i inne błędy         | Wystąpił błąd serwera. Spróbuj ponownie za chwilę.                |
| brak odpowiedzi          | Brak połączenia z serwerem. Spróbuj ponownie za chwilę.           |
| wygasła sesja            | Sesja wygasła. Zaloguj się ponownie.                              |
| po rejestracji           | Konto zostało utworzone. Zaloguj się.                             |
| puste pole               | To pole jest wymagane.                                            |
| zły format emaila        | Podaj poprawny adres email.                                       |
| za długi email           | Email może mieć najwyżej 254 znaki.                               |
| zła długość hasła        | Hasło musi mieć od 8 do 128 znaków.                               |
| zła długość nazwy        | Nazwa użytkownika musi mieć od 3 do 64 znaków.                    |
| strona 404               | Nie ma takiej strony.                                             |
| nieprzewidziany błąd     | Wystąpił nieprzewidziany błąd. Odśwież stronę.                    |

- Komunikat o błędzie API zwraca `getApiErrorMessage` z `app/utils/apiErrorMessage.ts`. Strona nie sprawdza statusu sama. Nowy kod błędu dostaje tekst w tym pliku.
- Funkcja wybiera tekst po `detail`, bo kontrakt ma w nim stałe wartości. Statusy w tabeli mówią tylko, z jaką odpowiedzią dana wartość przychodzi. Nieznane `detail` dostaje tekst o błędzie serwera.
- `Not authenticated` nie ma własnego tekstu. Na żądanie z bieżącym tokenem kończy sesję, a komunikat pokazuje logowanie. Odpowiedź, która przyszła po zmianie sesji, dostaje tekst o błędzie serwera, ale strony, która ją wysłała, już wtedy nie ma.
- Błąd spoza klienta API dostaje tekst o nieprzewidzianym błędzie, ten sam co w `error.vue`. Stała z tym tekstem stoi w `apiErrorMessage.ts`.
- Błędy pól stoją w schematach, a powody zakończenia sesji w magazynie sesji.
- Ten sam tekst stoi w kodzie raz. Komunikat o nieaktywnym koncie jest stałą w `apiErrorMessage.ts`, z której korzysta też magazyn sesji.
- Komunikat nad formularzem i na stronie ma `role="alert"`, żeby odczytał go czytnik ekranu i znalazł test. Błąd pola tej roli nie ma, bo czytnik odczytuje go razem z polem, przez `aria-describedby`.

## 14. Wygląd

Style to klasy Tailwinda 4 w szablonach. Podpina go wtyczka `@tailwindcss/vite` w `nuxt.config.ts` i plik `app/assets/css/main.css` z linią `@import "tailwindcss";`.

Pierwsza wersja packa ma proste, czytelne ekrany. Design dopracują późniejsze inicjatywy, więc implementacja nie dokłada motywu, biblioteki komponentów ani własnych kolorów.

## 15. Testy

| Rodzaj       | Katalog             | Komenda                 | Co sprawdza                                                   |
| ------------ | ------------------- | ----------------------- | ------------------------------------------------------------- |
| jednostkowe  | `test/unit/`        | `make test`             | schematy, klienta HTTP, adres powrotu, komunikaty             |
| stron        | `test/nuxt/`        | `make test`             | formularze, strony i sesję na podstawionych odpowiedziach API |
| integracyjne | `test/integration/` | `make test-integration` | klienta HTTP z prawdziwym backendem                           |
| happy path   | `test/happy-path/`  | `make happy-path`       | cały działający projekt                                       |

Czego nie wykryją:

- `make test` nie zauważy, że backend zmienił kontrakt albo że CORS jest zepsuty.
- `make test-integration` nie otwiera stron i nie sprawdza CORS, bo Node go nie stosuje.
- `make happy-path` sprawdza CORS dla odpowiedzi 401 i zapytań wstępnych, ale nie dla błędu 500, bo kontrakt nie ma sposobu, żeby go wywołać.
- Żaden test nie wykryje, że zbudowana strona nie uruchamia się w przeglądarce. Pack nie ma testów w przeglądarce, więc sprawdza to review, oglądając ekrany (`standard_review.md`).

Wszystkie trzy cele działają bez argumentów i pytań, bo są też dla weryfikacji w generatorze. Kończą się błędem, gdy test nie przejdzie i gdy nie ma żadnego testu.

### Konfiguracja

Każdy rodzaj jest osobnym projektem w `vitest.config.ts`. `test/nuxt/` ma środowisko `nuxt`, a pozostałe `node`. Adres API dla testów stron stoi w konfiguracji, więc testy nie czytają plików środowiskowych:

```ts
await defineVitestProject({
  test: {
    name: "nuxt",
    include: ["test/nuxt/**/*.test.ts"],
    environment: "nuxt",
    globals: true,
    environmentOptions: { nuxt: { overrides: { runtimeConfig: { public: { apiBaseUrl: "http://api.example.com" } } } } },
  },
});
```

Typy we wszystkich katalogach testów sprawdza `nuxt typecheck`, gdy `nuxt.config.ts` ma `typescript: { tsConfig: { include: ["../test/**/*"] } }`. Domyślnie Nuxt obejmuje tylko `test/nuxt/`.

### Testy stron

- Używają Testing Library i szukają elementów po etykiecie, roli i tekście.
- Uruchamiają całą aplikację przez `renderApp(adres)` z `test/fixtures/renderApp.ts`, więc przechodzą przez strażników, layout i wtyczkę. `error.vue` test renderuje osobno, bo nie należy do `app.vue`.
- Test podmienia `fetch` przez `vi.stubGlobal` i przywraca go po sobie. Dzięki temu sprawdza też klienta HTTP. Biblioteki do atrap nie ma. Podmianę robią `stubApi`, `stubApiByPath` i `stubMeResponses`, odpowiedź wysyłaną w chwili wybranej przez test daje `createPendingResponse`, a stan aplikacji między testami czyści `resetApp`.
- Kliknięcie w `NuxtLink` w teście nie zmienia strony. Zaślepka `RouterLink` z `@nuxt/test-utils` woła `preventDefault`, zanim zdarzenie dostanie vue-router, a ten pomija anulowane kliknięcie. Test sprawdza więc adres linku i przechodzi pod niego przez router, funkcją `followLink`. Kliknięcie sprawdza przejście w przeglądarce.
- Odpowiedzi z kontraktu budują funkcje z `test/fixtures/apiResponses.ts`, z `detail` dokładnie ze specyfikacji. Odpowiedź endpointu, którego kontrakt nie ma, stoi w teście, który jej używa, i powstaje przez `createJsonResponse` z tego samego pliku.

### Testy na działającym projekcie

Testy integracyjne i happy path działają w kontenerze, a tam `localhost` to sam kontener testu. Wołają więc backend pod `http://backend:8000`, a frontend pod `http://frontend:3000`. Adresy i porty hosta ustawia `environment` usługi `frontend-test`, a czyta je tylko `getRunningProject` z `test/fixtures/runningProject.ts`. Bez nich test kończy się błędem z nazwą zmiennej.

Klienta tworzy `createClient` z `test/fixtures/apiClient.ts`, ten sam co w testach jednostkowych. To klient aplikacji z tokenem, który test może zmienić, i z atrapą zapisującą koniec sesji.

Każdy pack backend-db słucha w kontenerze na porcie 8000, a generator ma uruchamiać w weryfikacji `test-integration`, a po nim `happy-path`. To moje decyzje z 2026-12-15, a ich miejsce jest w `4-architektura.md` rozdz. 13.4, 13.7.2 i 15.

Konto z testu zostaje w bazie działającego projektu. Email i nazwa są za każdym razem nowe, a email jest z domeny `example.com`, więc kolejny przebieg nie kończy się odpowiedzią 409. Daje je `createRegistrationData`.

Happy path sprawdza po kolei:

1. Strona z kontenera frontendu zawiera adres API z portem hosta. Test czeka na nią do 30 sekund, bo generator przed testami sprawdza tylko stan backendu. Porównuje całą wartość razem z cudzysłowem, bo `http://localhost:1800` jest początkiem `http://localhost:18000`.
2. Rejestracja, logowanie i pobranie danych przez `createApiClient`, czyli przez klienta aplikacji.
3. Odpowiedź backendu na żądanie z nagłówkiem `Origin` o wartości `http://localhost:<FRONTEND_PORT>` ma nagłówek CORS dla tego adresu. Dotyczy to też zapytania wstępnego `OPTIONS`.

## 16. Kontener

`Dockerfile` ma etapy `dependencies`, `test`, `build` i `runtime`, wszystkie na `node:26-trixie-slim`. Ostatni bierze z `build` tylko `.output/`, więc w obrazie aplikacji nie ma testów ani narzędzi. Obraz ustawia `NODE_ENV=production`. Proces działa jako użytkownik `node` i startuje komendą `node .output/server/index.mjs` na porcie 3000. Pliki `.output/` należą do roota, więc aplikacja nie może nadpisać własnego kodu. `COPY --from` zachowuje właściciela z etapu `build`, dlatego ma `--chown=root:root`.

`.dockerignore` pomija `node_modules/`, `.nuxt/`, `.output/`, `.env` i `.env.local`.

W `contributions/docker-compose.yml`:

- Usługa `frontend` wczytuje `frontend/.env` i `frontend/.env.local`. Nie ma `depends_on` na backend. Gdy backend nie wstanie, frontend działa i pokazuje brak połączenia.
- Healthcheck ma te same czasy co w packu FastAPI. Woła sam Node, bo obraz nie ma `curl`:

```text
fetch('http://127.0.0.1:3000/').then((response) => process.exit(response.ok ? 0 : 1), () => process.exit(1))
```

- Usługa `frontend-test` ma profil `test` i etap `test`. Cele `test`, `test-integration` i `happy-path` uruchamiają ją z inną komendą. Nie wczytuje plików środowiskowych. W `environment` ma `BACKEND_URL` i `FRONTEND_URL` z adresami w sieci kontenerów oraz `BACKEND_PORT` i `FRONTEND_PORT` z głównego `.env` projektu.

## 17. Nowa funkcja na przykładzie `notes`

Strona `/notes` pokazuje zalogowanemu listę jego notatek. Dochodzą trzy pliki:

| Plik                      | Co w nim jest                                                           |
| ------------------------- | ----------------------------------------------------------------------- |
| `app/types/note.ts`       | kształt notatki z API                                                   |
| `app/pages/notes.vue`     | strona ze strażnikiem `authenticated`, która pobiera listę przez `$api` |
| `test/nuxt/notes.test.ts` | lista, ładowanie i błąd na podstawionych odpowiedziach                  |

Gotowy kod tych trzech plików jest w README części, w sekcji Rozszerzanie. Stoi tylko tam, bo czyta go właściciel projektu, a drugi egzemplarz rozjechałby się z pierwszym.

Żaden istniejący plik się nie zmienia. Adres wynika z nazwy pliku, a wygasłą sesję, wyłączone konto i powrót po zalogowaniu obsługują klient, wtyczka i layout.

Na tym przykładzie opiera się test rozszerzalności ze `standard_architecture.md`. Gdy strona z listą wymaga zmiany w istniejącym pliku, podział kodu jest zły.

Kolejne pliki dochodzą tylko wtedy, gdy funkcja ich potrzebuje:

- formularz dodaje schemat w `app/schemas/note.ts` i jego test w `test/unit/`, a na stronie korzysta z `useForm`, `FormField` i `PasswordField`,
- stan potrzebny na kilku stronach dodaje magazyn w `app/stores/`,
- nowy kod błędu z API dostaje komunikat w `app/utils/apiErrorMessage.ts`.

## 18. Źródła

Dokumentację Nuxta agent czytał w wersji z tagu `v4.7.1`, a pozostałe strony 2026-12-15. Numer P to sprawdzenie na próbnym projekcie z 2026-12-15 albo na kodzie packa, w wersjach z dnia sprawdzenia. Które z nich są powtórzone na wersjach z sekcji 5, mówi wpis z 2026-12-19 w `REVIEW.md` inicjatywy `nuxt_template_pack_base`. Numery do P-29 opisuje `REVIEW.md` inicjatywy `nuxt_template_pack_requirements`, P-30 do P-36 `PLAN.md` inicjatywy `nuxt_template_pack_base`, a od P-37 jej `REVIEW.md`. Nowe twierdzenie o narzędziu dostaje tu źródło albo jest nazwane założeniem, które trzeba sprawdzić przebiegiem.

| Twierdzenie                                        | Źródło                                                                 |
| -------------------------------------------------- | ---------------------------------------------------------------------- |
| wersje z sekcji 5 działają razem                   | P-1, P-2, P-3, P-5, P-15                                               |
| Node.js wspierany przez Nuxta                      | pole `engines` paczki `nuxt` 4.7.1 w npm                               |
| `vue-tsc` bez TypeScriptu 7                        | https://nuxt.com/docs/4.x/guide/concepts/typescript                    |
| parser lintera do TypeScriptu 6.1                  | https://typescript-eslint.io/users/dependency-versions/                |
| podatności i `overrides`                           | P-12                                                                   |
| `--max-warnings 0`, wtyczka docstringów            | P-2                                                                    |
| autofix reguły docstringów                         | P-38                                                                   |
| skan bezpieczeństwa z ESLint 10                    | P-4                                                                    |
| Knip potrzebuje `nuxt prepare`                     | P-11                                                                   |
| testy poza skanem martwego kodu                    | https://knip.dev/features/production-mode, P-39                        |
| `.nuxtrc` zapisywany przez Nuxta                   | https://nuxt.com/docs/4.x/directory-structure/nuxtrc, P-40             |
| schemat Zoda w `runtimeConfig`                     | https://nuxt.com/docs/4.x/guide/going-further/runtime-config           |
| adres w HTML, zmiana bez budowania                 | P-6, P-47                                                              |
| brak zmiennej i pusta zmienna                      | P-5, P-7                                                               |
| `--dotenv`, serwer nie czyta plików środowiskowych | https://nuxt.com/docs/4.x/directory-structure/env                      |
| `make run`, zajęty port                            | P-14, P-20, P-21, P-48                                                 |
| telemetria                                         | https://github.com/nuxt/telemetry                                      |
| domyślne ponawianie w `ofetch`                     | https://github.com/unjs/ofetch                                         |
| limit czasu i zerwane połączenie w trakcie body    | P-37                                                                   |
| odpowiedź bez nagłówka CORS                        | P-46                                                                   |
| trzy rodzaje błędów, jedno żądanie                 | P-10                                                                   |
| pełny adres omija `baseURL`                        | P-23                                                                   |
| `useAsyncData` gubi błąd z własnym `cause`         | wynik kroku 1, Poprawki znalezione przy próbnym projekcie              |
| drugie 401, zmiana użytkownika                     | P-22, P-43                                                             |
| adres powrotu                                      | P-18, P-19, P-22                                                       |
| layouty i strażnicy                                | https://nuxt.com/docs/4.x/directory-structure/app/middleware           |
| status nieznanego adresu                           | P-8                                                                    |
| Zod liczy punkty kodowe                            | https://zod.dev/api, P-13                                              |
| rozjazdy walidacji                                 | P-13                                                                   |
| Tailwind w Nuxcie                                  | https://tailwindcss.com/docs/installation/framework-guides/nuxt        |
| projekty Vitesta i środowisko `nuxt`               | https://nuxt.com/docs/4.x/getting-started/testing, P-9                 |
| typy we wszystkich katalogach testów               | P-3                                                                    |
| ponowna próba i dane poprzedniej osoby             | P-26                                                                   |
| zapis użytkownika przez `watch` w layoucie         | P-36                                                                   |
| szablon tytułu z `templateParams`                  | P-30                                                                   |
| `NuxtLink` w `error.vue` czyści błąd               | P-31                                                                   |
| `NUXT_E4011` w trybie dev                          | P-45                                                                   |
| pole `status` w błędzie Nuxta                      | typ `NuxtError` w paczce `nuxt` 4.7.1                                  |
| `tsconfig.json` dla `nuxt typecheck`               | P-32                                                                   |
| nieużywany kod i paczki w Knipie                   | P-34                                                                   |
| skan a `obiekt[zmienna]`, kolejność błędów pól     | P-35                                                                   |
| kliknięcie w `NuxtLink` w testach stron            | P-44                                                                   |
| tekst po `detail`                                  | P-27                                                                   |
| powód wyjątku w polu `name`                        | https://eslint.org/docs/latest/use/configure/configuration-files, P-28 |
| `make test` w packu bez generatora                 | P-25, P-33                                                             |
| testy na działającym projekcie                     | P-16, P-17, P-29, P-49                                                 |
| obraz, użytkownik i healthcheck                    | P-15, P-50                                                             |
| przykład `notes`                                   | P-19, P-51                                                             |

## 19. Checklista

- Czy wersje w `package.json`, manifeście i sekcji 5 są takie same, a `npm audit` niczego nie zgłasza?
- Czy `make full-check` przechodzi, a każdy wyjątek w konfiguracji narzędzia ma zapisany powód?
- Czy strony wołają API tylko przez `$api`, ze ścieżką zamiast pełnego adresu?
- Czy każda decyzja z tabeli w sekcji 7 stoi w jednym pliku?
- Czy aplikacja zachowuje się tak jak w tabeli z sekcji 10, w każdym wierszu?
- Czy wylogowanie działa przy danych, w trakcie ładowania i po błędzie, a po nim nie widać danych poprzedniej osoby?
- Czy adres powrotu przechodzi przez `getRedirectPath`, a w adresie strony nie ma danych użytkownika?
- Czy teksty zgadzają się z tabelą z sekcji 13?
- Czy odpowiedzi z kontraktu pochodzą w testach z `test/fixtures/apiResponses.ts`, a happy path przechodzi dwa razy pod rząd?
- Czy kontener bez `NUXT_PUBLIC_API_BASE_URL` nie startuje, a z nią jest healthy i działa jako `node`?
- Czy ktoś otworzył zbudowaną stronę w przeglądarce i przeszedł rejestrację, logowanie i wylogowanie?
- Czy zmieniona reguła jest poprawiona w tym dokumencie, a nowe twierdzenie o narzędziu ma źródło w sekcji 18?
