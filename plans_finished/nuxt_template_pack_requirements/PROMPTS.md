# Prompty: nuxt_template_pack_requirements

Moje prompty do agenta z łańcucha tej inicjatywy, zapisane dosłownie z transkryptów Claude Code skillem `thesis-prompts`. Czas jest lokalny.

## 2026-12-15 14:03:11.624+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
zróbmy C:\wju\Thesis\plans\nuxt_template_pack_requirements
```

## 2026-12-15 14:09:44.151+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Gdzie frontend trzyma token i kto woła API? Fakty: token żyje 60 minut i nie ma odświeżania, backend FastAPI wpuszcza przez CORS tylko adres frontendu i nie przyjmuje ciasteczek, a architektura 14.5.5 zakłada, że frontend zna port backendu. W podglądzie każdej opcji jest przebieg krok po kroku.
Odpowiedź: SPA, sessionStorage (Recommended)

Pytanie: Test happy path działa w kontenerze, a tam localhost:<BACKEND_PORT> wskazuje na sam kontener testu. Musi więc wołać http://backend:<port w kontenerze>. FastAPI słucha tam na 8000, ale żaden dokument tego nie wymaga od innych backendów. Co z tym robimy?
Odpowiedź: Reguła w architekturze (Recommended)

Pytanie: Jakie wersje frameworka i języka? Manifest podaje Nuxta 4.6.2 i TypeScript 7.0. Siódemka odpada: dokumentacja Nuxta pisze, że sprawdzanie typów z nią nie działa, a parser lintera wspiera wersje poniżej 6.1. Najnowszy Nuxt to 4.7.1 (30.11.2026), najnowszy TypeScript 6 to 6.0.3.
Odpowiedź: Nuxt 4.7.1 i TS 6.0.3 (Recommended)

Pytanie: Na jakim Node.js stoi obraz frontendu? Nuxt 4.7.1 wspiera 22, 24 i 26. Node 26 jest Active LTS ze wsparciem do 30.04.2029, a 24 jest w fazie Maintenance do 30.04.2028. Na Twoim komputerze jest 24.18.0, co wystarcza do lokalnych komend.
Odpowiedź: Obraz 26, host 24 lub 26 (Recommended)
```

## 2026-12-15 14:10:35.521+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Token wygasł: użytkownik jest na chronionej stronie /app, klika coś, co woła API, i backend zwraca 401 Not authenticated. Co dalej?
Odpowiedź: Logowanie z powrotem (Recommended)

Pytanie: Konto wyłączono po zalogowaniu: użytkownik ma ważny token, a GET /api/v1/auth/me zwraca 403 Inactive user. Co widzi?
Odpowiedź: Wylogowanie z komunikatem (Recommended)

Pytanie: Użytkownik ma token w karcie i odświeża chronioną stronę, ale backend jest wyłączony albo zwraca 500, więc nie wiadomo, czy token jest ważny. Co widzi?
Odpowiedź: Komunikat i ponowienie (Recommended)

Pytanie: Rejestracja się udała (201). Backend zwraca wtedy dane użytkownika, ale nie token. Co dalej?
Odpowiedź: Strona logowania (Recommended)
```

## 2026-12-15 14:13:25.187+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Jakie adresy ma aplikacja i co jest pod adresem głównym? Specyfikacja 9.1 wymaga stron: logowania, rejestracji, aplikacji i 404, ale nie podaje adresów.
Odpowiedź: / to aplikacja (Recommended)

Pytanie: Jak strona staje się chroniona? Pytanie dotyczy osoby, która dopisuje nową stronę, np. notes.
Odpowiedź: Strona deklaruje ochronę (Recommended)

Pytanie: W jakim języku jest interfejs wygenerowanej aplikacji: przyciski, etykiety i komunikaty błędów? Dokumentacja i docstringi projektu są po polsku, identyfikatory po angielsku. Bez biblioteki do tłumaczeń, teksty stoją w kodzie.
Odpowiedź: Polski (Recommended)

Pytanie: Co pokazuje strona aplikacji po zalogowaniu? Specyfikacja nie mówi nic poza tym, że istnieje.
Odpowiedź: Dane użytkownika (Recommended)
```

## 2026-12-15 14:14:05.596+01:00

Etap: shape. Rodzaj: wiadomość w trakcie pracy. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
dodaj też, że design będzie dopracowany potem, w późniejszych inicjatywach
```

## 2026-12-15 14:15:41.418+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Czym formularze sprawdzają pola? Reguły są trzy: format i długość emaila, hasło 8-128 znaków, nazwa użytkownika 3-64, jeśli podana. Standard architektury dopuszcza nową bibliotekę dopiero, gdy framework nie wystarcza, a Nuxt nie ma własnej walidacji formularzy.
Odpowiedź: Własne funkcje (Recommended)

Pytanie: Kiedy użytkownik widzi błąd pola? Przykład: wpisuje hasło z 5 znaków i przechodzi dalej.
Odpowiedź: Po wysłaniu (Recommended)

Pytanie: Czy takie teksty komunikatów trafiają do standardu? Pełna lista jest w podglądzie. Komunikat dla 400 jest potrzebny, bo np. adres jan@firma.local przechodzi sprawdzenie we frontendzie, a backend go odrzuca bez podania pola.
Odpowiedź: Ze wskazówką (Recommended)

Pytanie: Jak powstaje wygląd? Ekrany są cztery, w tym dwa formularze. Właściciel projektu i tak zastąpi wygląd własnym.
Odpowiedź: Tailwind 4.3.5
```

## 2026-12-15 14:21:14.698+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Czym jest test happy path? Architektura 12.5 wymaga, żeby rejestrował, logował i pobierał dane tym samym klientem HTTP co strony. Żaden inny test w weryfikacji nie sprawdza CORS ani tego, czy przeglądarka zna dobry adres backendu.
Odpowiedź: najpierw doprecyzuj, jaki jest koszt playwrighta, czy to otwiera realną przeglądarkę czy tylko używa silnika i ile by to ważyło. Jestem sceptyczny i bliżej mi do samego http

Pytanie: KA-TEST-04 wymaga testów integracyjnych frontend-backend, ale nie mówi, gdzie się uruchamiają. Generator w weryfikacji odpala tylko make test i make happy-path. Przykład testu: logowanie złym hasłem pokazuje komunikat.
Odpowiedź: Osobny cel

Pytanie: Gdzie aplikacja trzyma informację, kto jest zalogowany, żeby widziały ją strony, strażnik i klient HTTP? Sam token leży w sessionStorage, a chodzi o stan w pamięci: dane użytkownika i to, czy jest zalogowany.
Odpowiedź: pinia, i pamiętaj, że chcemy zrobić docelową, łatwo rozszerzalna plikację, więc jest sens użyć po prostu znanych technologii będących dobrymi praktykami w dużych projektach
```

## 2026-12-15 14:23:52.229+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Happy path po doprecyzowaniu. Playwright nie otwiera okna, odpala prawdziwy silnik Chromium bez interfejsu: 138 MB pobierania plus biblioteki systemowe (niezmierzone), a nie 999 MB, które podałem wcześniej. Z kolei wariant HTTP da się wzmocnić o sprawdzenie CORS i adresu API.
Odpowiedź: HTTP i sprawdzenie CORS (Recommended)

Pytanie: Testy integracyjne mają osobny cel w makefile, np. make test-integration. Czy generator odpala go w weryfikacji? Kroki 9 i 10 są jeszcze nienapisane, a KA-TEST-04 wymaga tylko, żeby projekt zawierał takie testy.
Odpowiedź: Tak, generator go odpala (Recommended)

Pytanie: Wracam do walidacji formularzy. Wybrałeś własne funkcje, zanim powiedziałeś, że pack ma używać znanych technologii z dużych projektów. Przy tej zasadzie poleciłbym schematy. Zmieniasz?
Odpowiedź: Zod 4.6.7 (Recommended)
```

## 2026-12-15 14:26:26.105+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Jaki układ plików ma aplikacja? Oba są opisane w dokumentacji Nuxta. W podglądzie jest pełne drzewo, a pytanie brzmi: gdzie trafia nowa funkcja, np. notes?
Odpowiedź: Katalogi Nuxta (Recommended)

Pytanie: Czym formatować kod frontendu? Standard wymaga jednego formatera, linii do 200 znaków i domyślnych ustawień w reszcie. Błędy i tak sprawdza ESLint z oficjalnego modułu Nuxta.
Odpowiedź: Prettier 3.10.3 (Recommended)

Pytanie: Standard wymaga celu make security. W Pythonie robi to bandit, a w TypeScripcie nie ma bezpośredniego odpowiednika. Standard pozwala też cel pominąć, jeśli poda się powód. Co robimy?
Odpowiedź: ESLint z regułami bezpieczeństwa (Recommended)

Pytanie: Jak testy stron znajdują przycisk albo pole? Standard testów mówi: po tym, co widzi użytkownik, np. po etykiecie, a nie po klasie CSS. Oba warianty wspiera oficjalny pakiet testowy Nuxta.
Odpowiedź: Testing Library (Recommended)
```

## 2026-12-15 14:28:30.547+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Czy kontener frontendu ma healthcheck i czy czeka na backend? Kryteria wymagają stanu healthy tylko od backendu. Przykład: backend nie wstaje przez błąd migracji.
Odpowiedź: Healthcheck, bez czekania (Recommended)

Pytanie: Manifest podaje złe wersje (Nuxt 4.6.2, TypeScript 7.0), a wkład do docker-compose.yml nie wczytuje .env.local. Kiedy to poprawić? Seed mówi, że wynikiem tej inicjatywy jest dokument, a nie kod.
Odpowiedź: Teraz

Pytanie: Co się dzieje ze standard_nuxt.md po zrobieniu packa? Zapowiedziałeś późniejsze inicjatywy, np. dopracowanie designu. Plik leży obok manifestu i nie trafia do wygenerowanego projektu.
Odpowiedź: Żyje razem z packiem (Recommended)

Pytanie: Zostało 14 drobnych ustaleń, które wynikają z Twoich decyzji. Pełna lista jest w podglądzie. Zatwierdzasz? Zmianę wpisz w Other, podając numer.
Odpowiedź: Zatwierdzam wszystkie (Recommended)
```

## 2026-12-15 14:34:50.949+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Tak, odpal PRD
```

## 2026-12-15 14:36:38.212+01:00

Etap: PRD i plan. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: e8600ea0.

```text
Pytanie: Pięć reguł w standard_nuxt opiera się na założeniach, których nie potwierdza dokumentacja: lint i typy z TypeScriptem 6.0.3, eslint-plugin-security z ESLint 10, adres API w HTML strony SPA, zatrzymanie startu przy braku zmiennej i status HTTP nieznanego adresu. Kiedy je sprawdzić?
Odpowiedź: W tej inicjatywie (Recommended)

Pytanie: Mapa standardów (docs/standards/README.md, sekcja Granice nierozstrzygnięte) każe nie rozstrzygać dwóch spraw, które w wywiadzie już rozstrzygnąłeś: wersji TypeScriptu (6.0.3) i miejsca testów integracyjnych (osobny cel test-integration). Co z tymi dwoma punktami?
Odpowiedź: Usunąć w tej inicjatywie (Recommended)
```

## 2026-12-15 15:44:58.854+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: c97c8b40.

```text
zaimplementuj C:\wju\Thesis\plans\nuxt_template_pack_requirements
```

## 2026-12-15 16:03:09.084+01:00

Etap: implementacja. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: c97c8b40.

```text
Pytanie: Sprawdzenie P-12: `npm audit` na przypiętych wersjach packa Nuxta zgłasza 14 podatności (1 wysoka w `tar`, 13 średnich w `glob` i `minimatch`). Wszystkie siedzą w narzędziach do budowania i testów, a nie w zbudowanym serwerze. Poprawione wersje istnieją, ale Nuxt 4.7.1 i @vue/test-utils 2.6.0 jeszcze ich nie przyjmują, więc samo podniesienie wersji nic nie daje. Co ma zapisać standard?
Odpowiedź: Pole overrides (Recommended)
```

## 2026-12-15 16:34:10.991+01:00

Etap: implementacja. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: c97c8b40.

```text
Pytanie: Jaki tekst ma zobaczyć użytkownik, gdy w aplikacji Nuxta poleci nieprzewidziany błąd, np. wyjątek w kodzie strony? Pokazuje go app/error.vue, ten sam plik co stronę 404. W tabeli komunikatów, którą zatwierdziłeś, jest tylko tekst dla 404: Nie ma takiej strony.
Odpowiedź: Osobny tekst (Recommended)
```

## 2026-12-15 16:39:35.111+01:00

Etap: review. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: c97c8b40.

```text
Tak, zamknij
```
