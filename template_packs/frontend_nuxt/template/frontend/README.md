# Nuxt Frontend

## Co to jest

Ten frontend to baza, z której można rozwinąć dowolną aplikację. Zawiera ekrany i logikę konta użytkownika, których potrzebuje prawie każda większa aplikacja.

Zapewnia:

- rejestrację i logowanie za pomocą emaila
- sesję z tokenem JWT, która przeżywa odświeżenie strony i kończy się po wygaśnięciu tokena albo wyłączeniu konta
- stronę z danymi zalogowanego użytkownika i wylogowanie
- ochronę stron, które wymagają logowania, z powrotem na nie po zalogowaniu
- formularze sprawdzane tymi samymi regułami co w backendzie
- komunikaty o błędach API i stronę 404

Frontend zna backend tylko przez kontrakt HTTP API, więc działa z każdym backendem, który go spełnia.

## Stack

- Nuxt 4 i Vue 3 w TypeScripcie, jako aplikacja działająca w przeglądarce (SPA)
- Pinia do wspólnego stanu
- Zod do walidacji formularzy i konfiguracji
- ofetch do żądań HTTP
- Tailwind CSS 4 do stylów
- Vitest z `@nuxt/test-utils` i Testing Library do testów
- ESLint, Prettier i `vue-tsc` do stylu i typów
- Knip, `eslint-plugin-security` i `npm audit` do martwego kodu, zależności i bezpieczeństwa

## Uruchomienie

Frontend uruchamia Docker Compose z roota projektu, razem z pozostałymi częściami. Wymaga Docker Engine 25 lub nowszego i Docker Compose v2. Komendy `docker compose` z tego README wywołuje się w roocie projektu.

Aplikację serwuje serwer Node z `nuxt build`. Port hosta frontendu to `FRONTEND_PORT` z głównego `.env`, a w kontenerze frontend zawsze słucha na porcie `3000`. Poprawny stan w `docker compose ps` to `frontend` w stanie `Up (healthy)`.

Frontend nie czeka na backend. Gdy backend nie działa, strony się otwierają. Brak połączenia z serwerem strona po zalogowaniu pokazuje od razu, a logowanie i rejestracja dopiero po wysłaniu formularza.

### Szybkie sprawdzenie

Otwórz `http://localhost:<FRONTEND_PORT>`:

1. Bez logowania zamiast strony głównej otwiera się logowanie.
2. Przejdź do rejestracji i załóż konto. Wracasz na logowanie z komunikatem i wpisanym emailem.
3. Zaloguj się. Strona główna pokazuje Twoje konto z emailem i nazwą użytkownika, jeśli była podana.
4. Odśwież stronę. Nadal widać dane konta.
5. Kliknij Wyloguj się. Otwiera się logowanie, a strona główna znowu go wymaga.

## Struktura

```text
frontend/
|-- app/
|   |-- app.vue             szkielet aplikacji: layout i strona
|   |-- error.vue           strona 404 i nieprzewidziany błąd
|   |-- assets/css/         main.css z importem Tailwinda
|   |-- components/         FormField i PasswordField, czyli pola formularzy
|   |-- composables/        useForm, czyli przebieg formularza
|   |-- layouts/            default dla stron po zalogowaniu i public dla logowania i rejestracji
|   |-- middleware/         strażnicy stron: authenticated i guest
|   |-- pages/              strony, po jednym pliku na adres
|   |-- plugins/api.ts      klient API dla stron, dostępny jako $api
|   |-- schemas/            reguły pól formularzy
|   |-- stores/session.ts   sesja: token, użytkownik i komunikat dla strony logowania
|   |-- types/              kształty danych z API
|   |-- utils/              klient HTTP, komunikaty błędów i adres powrotu po zalogowaniu
|-- test/
|   |-- fixtures/           odpowiedzi API, start aplikacji i dane kont, wspólne dla testów
|   |-- unit/               testy jednostkowe: klient HTTP, schematy, komunikaty i adres powrotu
|   |-- nuxt/               testy stron na podstawionych odpowiedziach API
|   |-- integration/        testy klienta HTTP z działającym backendem
|   |-- happy-path/         test całego działającego projektu
|-- nuxt.config.ts          konfiguracja aplikacji i zmienne środowiskowe
|-- vitest.config.ts        podział testów na rodzaje
```

## Rozszerzanie

Nowa strona to nowy plik w `app/pages/`. Adres wynika z nazwy pliku, a istniejących plików się nie zmienia. Przykład dodaje stronę `/notes` z listą notatek zalogowanego użytkownika. Zakłada, że backend ma endpoint `GET /api/v1/notes`, który zwraca listę obiektów z polami `id` i `title`.

1. `app/types/note.ts` - kształt notatki, z polami nazwanymi tak jak w API:

```ts
/** Notatka w kształcie, który zwraca API. */
export interface Note {
  id: number;
  title: string;
}
```

2. `app/pages/notes.vue` - strona ze strażnikiem `authenticated`, która pobiera listę i pokazuje ładowanie, błąd z ponowną próbą albo dane:

```vue
<script setup lang="ts">
import type { Note } from "~/types/note";

definePageMeta({ middleware: "authenticated" });
useHead({ title: "Notatki" });

const { $api } = useNuxtApp();
const { data: notes, error, pending, refresh } = await useAsyncData("notes", () => $api<Note[]>("/api/v1/notes"), { lazy: true });
</script>

<template>
  <section class="flex flex-col items-start gap-4">
    <h1 class="text-2xl font-semibold">Notatki</h1>
    <template v-if="error && !pending">
      <p role="alert">{{ getApiErrorMessage(error) }}</p>
      <button type="button" class="rounded border border-gray-300 px-3 py-1 text-sm" @click="refresh()">Spróbuj ponownie</button>
    </template>
    <ul v-else-if="notes">
      <li v-for="note in notes" :key="note.id">{{ note.title }}</li>
    </ul>
    <p v-else>Ładowanie...</p>
  </section>
</template>
```

3. `test/nuxt/notes.test.ts` - test strony na podstawionych odpowiedziach API:

```ts
import { screen } from "@testing-library/vue";
import { afterEach, describe, expect, it } from "vitest";

import { createJsonResponse, createServerErrorResponse, createUser, ME_PATH } from "../fixtures/apiResponses";
import { createPendingResponse, renderApp, resetApp, stubApi } from "../fixtures/renderApp";

const NOTES_PATH = "/api/v1/notes";
const NOTES = [
  { id: 1, title: "Zakupy" },
  { id: 2, title: "Plan tygodnia" },
];

/** Otwiera `/notes` jako zalogowany użytkownik, a na żądanie o notatki odpowiada tym, co poda test. Zwraca listę wysłanych żądań. */
async function renderNotes(notesResponse: Response | Promise<Response>) {
  const requests = stubApi(({ path }) => (path === ME_PATH ? createJsonResponse(200, createUser()) : notesResponse));
  await renderApp("/notes", { token: "token-testowy" });

  return requests;
}

afterEach(resetApp);

describe("notes page", () => {
  it("shows the notes", async () => {
    await renderNotes(createJsonResponse(200, NOTES));

    expect(await screen.findByText("Zakupy")).toBeDefined();
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
  });

  it("shows the loading text until the notes arrive", async () => {
    const { response, send } = createPendingResponse();
    const requests = await renderNotes(response);

    await expect.poll(() => requests.map(({ path }) => path)).toContain(NOTES_PATH);
    expect(screen.getByText("Ładowanie...")).toBeDefined();

    send(createJsonResponse(200, NOTES));

    expect(await screen.findByText("Zakupy")).toBeDefined();
    expect(screen.queryByText("Ładowanie...")).toBeNull();
  });

  it("shows a message after a server error", async () => {
    await renderNotes(createServerErrorResponse());

    expect((await screen.findByRole("alert")).textContent).toBe("Wystąpił błąd serwera. Spróbuj ponownie za chwilę.");
  });
});
```

4. W katalogu `frontend` uruchom `make full-check`, a za pierwszym razem przed nim `make install`. Potem przebuduj projekt przez `docker compose up -d --build`. Strona jest pod `http://localhost:<FRONTEND_PORT>/notes`.

Wygasłą sesję, wyłączone konto i powrót na `/notes` po zalogowaniu obsługuje już to, co jest. Strona bez strażnika `authenticated` i z `definePageMeta({ layout: "public" })` jest dostępna bez logowania.

Kolejne pliki dochodzą, gdy funkcja ich potrzebuje:

- formularz ma schemat w `app/schemas/note.ts` i jego test w `test/unit/note.test.ts`, a strona korzysta z `useForm`, `FormField` i `PasswordField`, tak jak `app/pages/register.vue`
- stan potrzebny na kilku stronach trafia do nowego magazynu w `app/stores/`
- nowa wartość `detail` w błędach API dostaje komunikat w `app/utils/apiErrorMessage.ts` i przypadek w jego teście

## Zasady kodu

### Gdzie zapadają decyzje

Każda decyzja stoi w jednym pliku, a reszta kodu go woła. Strona sama nie ustawia nagłówka z tokenem, nie sprawdza statusu odpowiedzi i nie przekierowuje po wygaśnięciu sesji.

| Decyzja                                          | Plik                                                |
| ------------------------------------------------ | --------------------------------------------------- |
| wysłanie żądania i rozpoznanie błędu             | `app/utils/apiClient.ts`                            |
| co robi aplikacja, gdy backend odrzuci sesję     | `app/plugins/api.ts`                                |
| tekst błędu API                                  | `app/utils/apiErrorMessage.ts`                      |
| kto jest zalogowany i gdzie leży token           | `app/stores/session.ts`                             |
| wejście na stronę                                | `app/middleware/`                                   |
| adres powrotu po zalogowaniu                     | `app/utils/redirectPath.ts`                         |
| pobranie użytkownika, ponowna próba, wylogowanie | `app/layouts/default.vue`                           |
| przebieg formularza                              | `app/composables/useForm.ts`                        |
| wygląd pola                                      | `app/components/FormField.vue`, `PasswordField.vue` |
| reguły pól                                       | `app/schemas/`                                      |

### Żądania i błędy

- Strona woła API tylko przez `$api`, ze ścieżką od ukośnika. Pełnego adresu nie przepuszcza typ parametru, bo token trafiłby wtedy na obcy serwer.
- Dane do wyświetlenia pobiera `useAsyncData` z opcją `lazy`. Strona ma trzy stany: ładowanie, błąd z przyciskiem Spróbuj ponownie i dane. Warunek `error && !pending` chowa poprzedni błąd na czas ponownej próby.
- Nieudane żądanie kończy się wyjątkiem `ApiError` z polem `kind`: `contract` to błąd opisany w kontrakcie, `server` każda inna odpowiedź z błędem, a `no-response` brak odpowiedzi. Tekst dla użytkownika zwraca `getApiErrorMessage`.
- Odpowiedź bez nagłówka CORS przeglądarka ukrywa przed aplikacją, więc użytkownik widzi wtedy brak połączenia, choć backend odpowiedział. Przyczynę pokazuje konsola przeglądarki i log backendu.
- Żądanie ma limit 10 sekund i nie jest ponawiane samo. Ponawia je tylko użytkownik.
- Odpowiedź 401 na żądanie z tokenem, a także 403 z `detail` równym `Inactive user`, kończy sesję i otwiera logowanie. Awaria backendu nikogo nie wylogowuje.

### Sesja i bezpieczeństwo

- Token leży w `sessionStorage` i dotyka go tylko `app/stores/session.ts`. Znika przy wylogowaniu i razem z kartą przeglądarki.
- O dostępie do danych decyduje backend. Strażnik strony jest wygodą dla użytkownika, a nie zabezpieczeniem.
- Danych użytkownika nie ma w adresie strony ani w konsoli.
- Dane z API trafiają na stronę jako tekst. `v-html` zgłasza `make security`, bo wstrzyknięty skrypt odczytałby token.

### Formularze

- Formularz ma jeden schemat Zoda z tymi samymi regułami co backend, który przy błędnych danych nie wskazuje pola.
- Poprawność adresu email każda biblioteka rozumie trochę inaczej, więc backend może odrzucić dane, które przeszły przez formularz. Użytkownik dostaje wtedy osobny komunikat.
- Pole pokazuje jeden błąd po wysłaniu, a poprawienie pola go usuwa. Przycisk jest zablokowany, dopóki trwa wysyłanie.

### Styl

- Funkcje, klasy i metody mają docstringi po polsku, a nazwy w kodzie są po angielsku. Komentarzy w treści funkcji nie ma. Pola z API zachowują pisownię z kontraktu, np. `access_token`.
- Teksty interfejsu są po polsku i stoją w kodzie. Style to klasy Tailwinda w szablonach.
- Pliki w `app/utils/` i `app/schemas/` importują wszystko jawnie, bo testy jednostkowe uruchamiają je bez Nuxta. Reszta kodu w `app/` korzysta z automatycznych importów Nuxta.
- Funkcja ma złożoność cyklomatyczną najwyżej 10. Komentarzy, które wyłączają narzędzie, nie ma. Fałszywy alarm trafia do konfiguracji narzędzia, z powodem.

### Co ma mieć test

- Nowa strona: dane, ładowanie i błąd, w `test/nuxt/`. Elementy znajduje się po tekście, etykiecie i roli, a nie po klasie CSS.
- Nowa reguła pola: wartość po obu stronach granicy, w `test/unit/`.
- Podstawiona odpowiedź API ma kształt i `detail` z kontraktu i powstaje funkcją z `test/fixtures/apiResponses.ts`.

## Konfiguracja

Zmienne środowiskowe czyta tylko `nuxt.config.ts`, a reszta kodu bierze wartości z `useRuntimeConfig()`.

| Zmienna                    | Domyślnie      | Opis                                                                 |
| -------------------------- | -------------- | -------------------------------------------------------------------- |
| `NUXT_PUBLIC_API_BASE_URL` | brak, wymagana | adres backendu widziany z przeglądarki, z portem hosta i bez ścieżki |

- Generator zapisał ją w `.env.local` z portem backendu, np. `http://localhost:8000`. Plik `.env` jest pusty, bo frontend nie ma sekretów. Wszystko, co dostaje, widać w przeglądarce.
- Serwer czyta zmienną przy starcie i wstawia ją do strony. Po zmianie w `.env.local` wystarczy `docker compose up -d frontend`, bez budowania obrazu.
- Bez zmiennej kontener kończy się błędem, który podaje jej nazwę. Pustej wartości Nuxt nie zgłasza, a żądania trafiają wtedy do samego frontendu i wyglądają na udane, choć konto nie powstaje.
- Port backendu stoi w dwóch miejscach. Po zmianie `BACKEND_PORT` w głównym `.env` zmień też port w `NUXT_PUBLIC_API_BASE_URL`. Po zmianie `FRONTEND_PORT` dopisz nowy adres frontendu do listy CORS w konfiguracji backendu.

## Testy i komendy developerskie

### Docker

Komendy wywołuje się w roocie projektu.

| Komenda                           | Co robi                                       |
| --------------------------------- | --------------------------------------------- |
| `docker compose up -d --build`    | buduje obrazy i uruchamia projekt             |
| `docker compose ps`               | pokazuje stan usług                           |
| `docker compose logs -f frontend` | śledzi log serwera frontendu                  |
| `docker compose stop frontend`    | zatrzymuje sam frontend, np. przed `make run` |
| `docker compose down`             | zatrzymuje i usuwa kontenery projektu         |

### Testy

Testy działają w kontenerze `frontend-test`, więc na hoście wystarczą Docker i make. Komendy wywołuje się w katalogu `frontend`.

| Komenda                 | Co sprawdza                                                         | Potrzebuje działającego projektu |
| ----------------------- | ------------------------------------------------------------------- | -------------------------------- |
| `make test`             | testy jednostkowe i testy stron, na podstawionych odpowiedziach API | nie                              |
| `make test-integration` | klient HTTP aplikacji z prawdziwym backendem                        | tak                              |
| `make happy-path`       | adres API na stronie, rejestracja, logowanie, dane konta i CORS     | tak                              |

Działający projekt uruchamia `docker compose up -d --build`. `make test-integration` i `make happy-path` zakładają w jego bazie nowe konta z adresami w domenie `example.com`, więc można je wywoływać wiele razy.

Każda komenda buduje etap `test` z `Dockerfile` i uruchamia w nim Vitest. Kontener znika po testach, a obraz zostaje, więc kolejne uruchomienia korzystają z cache. Usługa `frontend-test` ma profil `test`, więc `docker compose up` jej nie uruchamia. Nie dostaje plików `.env` i `.env.local`. Adresy usług i porty dla testów na działającym projekcie ustawia jej `docker-compose.yml`, a czyta je `test/fixtures/runningProject.ts`.

Vitest koloruje wyjście także wtedy, gdy nie trafia ono na terminal. Dlatego przy zapisie do pliku, np. `make test > test.log`, makefile wyłącza kolory zmienną `NO_COLOR`.

Testy stron uruchamiają całą aplikację, razem ze strażnikami, layoutem i klientem API, a podmieniają tylko `fetch`. Osobno, bez całej aplikacji, sprawdzane są `error.vue`, magazyn sesji i `useForm`. Żaden test nie otwiera zbudowanej strony w przeglądarce, więc zmianę na ekranie trzeba obejrzeć samemu. Najważniejsze funkcje z `test/fixtures/`:

| Funkcja                    | Plik                | Co daje                                                                       |
| -------------------------- | ------------------- | ----------------------------------------------------------------------------- |
| `renderApp`                | `renderApp.ts`      | aplikacja pod podanym adresem, opcjonalnie z tokenem zalogowanego użytkownika |
| `stubApi`, `stubApiByPath` | `renderApp.ts`      | odpowiedzi w miejscu backendu i lista wysłanych żądań                         |
| `createPendingResponse`    | `renderApp.ts`      | odpowiedź, którą test wysyła wtedy, gdy sam zdecyduje                         |
| `getFieldError`            | `renderApp.ts`      | błąd pokazany przy polu o podanej etykiecie                                   |
| `resetApp`                 | `renderApp.ts`      | czysty stan aplikacji, wołany po każdym teście                                |
| `createJsonResponse`       | `apiResponses.ts`   | odpowiedź API z podanym statusem i body                                       |
| `createClient`             | `apiClient.ts`      | klient HTTP aplikacji z tokenem, który test może zmieniać                     |
| `createRegistrationData`   | `runningProject.ts` | dane nowego użytkownika dla testów na działającym projekcie                   |

### Uruchomienie bez Dockera

`make run` uruchamia frontend na hoście z przeładowaniem po zmianie w kodzie, na porcie `FRONTEND_PORT` z głównego `.env` i z adresem API z `.env.local`. Backend może dalej działać w Dockerze, ale kontener frontendu trzeba najpierw zatrzymać, bo zajmuje ten sam port:

```bash
docker compose stop frontend
```

Potem w katalogu `frontend`:

```bash
make install
make run
```

### Narzędzia jakości

Lint, typecheck i pozostałe narzędzia uruchamia się lokalnie na hoście, w katalogu `frontend`. Potrzebujesz make, npm i Node.js w wersji `^22.22.3 || ^24.15.0 || >=26.0.0`.

```bash
make install
make check
```

`make check` to szybkie sprawdzenie bez testów. Wszystkie sprawdzenia razem z `make test` uruchamia `make full-check`.

Spis komend `make`:

| Komenda                 | Co robi                                                                 |
| ----------------------- | ----------------------------------------------------------------------- |
| `make install`          | instaluje zależności w wersjach z `package-lock.json`                   |
| `make prepare`          | generuje typy i konfigurację w `.nuxt/`, z których korzystają narzędzia |
| `make lint`             | sprawdza kod ESLintem, a formatowanie Prettierem                        |
| `make format`           | formatuje kod i poprawia to, co ESLint umie poprawić sam                |
| `make typecheck`        | sprawdza typy, także w szablonach `.vue` i w testach                    |
| `make deps`             | sprawdza Knipem, czy zależności zgadzają się z importami                |
| `make deadcode`         | szuka Knipem nieużywanych plików, eksportów i typów                     |
| `make security`         | szuka niebezpiecznych konstrukcji w kodzie                              |
| `make audit`            | sprawdza, czy zależności mają znane podatności                          |
| `make test`             | uruchamia testy jednostkowe i testy stron w kontenerze                  |
| `make test-integration` | uruchamia testy z backendem działającego projektu                       |
| `make happy-path`       | uruchamia test całego działającego projektu                             |
| `make check`            | lint, typecheck i deps                                                  |
| `make full-check`       | lint, typecheck, deps, deadcode, security, audit i `make test`          |
| `make run`              | uruchamia frontend na hoście z przeładowaniem po zmianie                |

Konfiguracja narzędzi jest w `eslint.config.mjs`, `eslint.security.config.mjs`, `.prettierrc` i `knip.json`. Katalog `.vscode/` poleca rozszerzenia VS Code i formatuje pliki przy zapisie.
