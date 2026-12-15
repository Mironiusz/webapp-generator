# Shape: wymagania dla template packa Nuxta i dokument `standard_nuxt`

Stan dokumentu: 2026-12-15, wywiad zamknięty
Regulator: C:100

## Problem

Pack `frontend_nuxt` ma powstać z agentem, a dokumenty fazy 1 mówią tylko, co frontend ma robić. Nie mówią, czym i jak: brakuje decyzji o narzędziach, wersjach, strukturze plików, routingu i szczegółach implementacyjnych. Bez nich agent podejmowałby te decyzje sam, w trakcie pisania kodu.

Wynikiem inicjatywy jest dokument `standard_nuxt`, którym agent kieruje się przy implementowaniu packa.

## Odbiorca i wyzwalacz

- Dokument czyta agent, który implementuje pack, i ja, gdy oceniam jego pracę.
- Skutki decyzji odczuwa osoba, która rozwija wygenerowany projekt. Osoba, która uruchamia generator, zobaczy je tylko przez to, czy `make test` i `make happy-path` przechodzą w weryfikacji.
- Wyzwalaczem jest start sekcji 3 z `BACKLOG.md`, czyli packa Nuxta.

## Stan obecny

Repozytorium:

- Pack ma `manifest.yaml`, `contributions/docker-compose.yml` i pusty katalog `template/frontend/`. Nie ma w nim kodu.
- Manifest podaje Nuxta 4.6.2 i TypeScript 7.0, port 3000 i pustą listę sekretów.
- `contributions/docker-compose.yml` wczytuje tylko `frontend/.env`. Adres API trafi do `.env.local`, bo tam generator podmienia tokeny portów (`4-architektura.md` rozdz. 14.5.5), więc usługa musi wczytywać oba pliki (`standard_config.md`, Gdzie stoi wartość).
- Plik obok `manifest.yaml` nie trafia do projektu i nie przeszkadza generatorowi: `generator/registry/resolver.py` sprawdza tylko manifest, `template/` i `contributions/`, a `generator/planning/planner.py` kopiuje tylko katalogi części.
- Backend FastAPI wpuszcza przez CORS tylko `http://localhost:<FRONTEND_PORT>`, metody GET, POST i OPTIONS oraz nagłówki `Authorization` i `Content-Type`, bez ciasteczek (`allow_credentials=False`). Token żyje 60 minut i nie ma tokena odświeżającego.
- W kontenerze backend FastAPI słucha na porcie 8000. Żaden dokument nie mówi, że każdy backend ma słuchać na tym samym porcie wewnątrz sieci Dockera.

Źródła zewnętrzne, odczytane 2026-12-15:

- Najnowszy Nuxt to 4.7.1 z 30.11.2026, a 4.6.2 jest z 16.10.2026. Nuxt 5 nie jest wydany. Źródło: rejestr npm, https://nuxt.com/blog.
- `vue-tsc`, czyli narzędzie do sprawdzania typów w plikach `.vue`, nie działa z TypeScriptem 7, a dokumentacja Nuxta każe instalować TypeScript 6. Źródło: https://nuxt.com/docs/4.x/guide/concepts/typescript.
- Parser, z którego korzysta `@nuxt/eslint`, wspiera TypeScript od 4.8.4 do wersji poniżej 6.1. Źródło: https://typescript-eslint.io/users/dependency-versions/. Najnowszy TypeScript 6 to 6.0.3.
- Nuxt wymaga Node.js `^22.22.3 || ^24.15.0 || >=26.0.0` (rejestr npm). Node 26 jest Active LTS, a 24 i 22 są w fazie Maintenance. Źródło: https://endoflife.date/nodejs.
- Zmienne `NUXT_` nadpisują `runtimeConfig` przy starcie, ale tylko dla kluczy zadeklarowanych w `nuxt.config.ts`. Zbudowany serwer nie czyta pliku `.env`, a serwer deweloperski czyta domyślnie tylko `.env`, inny plik wskazuje `--dotenv`. Źródło: https://nuxt.com/docs/4.x/guide/going-further/runtime-config i https://nuxt.com/docs/4.x/directory-structure/env.
- `$fetch` ponawia raz żądania, które niczego nie zapisują, a limitu czasu domyślnie nie ma. Źródło: https://github.com/unjs/ofetch.

Rozjazdy walidacji, sprawdzone 2026-12-15 na schemacie rejestracji packa FastAPI:

| Wartość                             | Backend   | Zwykłe sprawdzenie we frontendzie |
| ----------------------------------- | --------- | --------------------------------- |
| `jan@firma.local`, `jan@firma.test` | odrzuca   | przepuszcza                       |
| `a@b`                               | odrzuca   | `type="email"` przepuszcza        |
| email ze znakami spoza ASCII        | przyjmuje | odrzuca                           |
| puste `username`                    | odrzuca   | zależy od kodu                    |
| hasło z 4 emoji                     | odrzuca   | `length` liczy 8 i przepuszcza    |

Narzędzia, odczytane 2026-12-15:

- Knip 6.56.0 zna katalog `app/` i czyta listę automatycznych importów z `.nuxt/`, więc wymaga wcześniejszego `nuxt prepare`. Źródło: kod wtyczki Nuxta w paczce `knip`.
- Moduł `@nuxt/eslint` 1.17.0 wspiera ESLint 9 i 10. Zgodności `eslint-plugin-security` 4.2.1 z ESLint 10 README nie podaje, więc potwierdzi ją przebieg. Źródło: https://nuxt.com/modules/eslint, https://github.com/eslint-community/eslint-plugin-security.
- Tailwind 4 podpina się w Nuxcie wtyczką `@tailwindcss/vite`. Źródło: https://tailwindcss.com/docs/installation/framework-guides/nuxt.

## Przyczyna źródłowa i historia łatek

nie dotyczy: nowa funkcjonalność

## Najmniejszy sensowny zakres

1. Dokument `template_packs/frontend_nuxt/standard_nuxt.md`, obok `manifest.yaml`. Seed mówi o folderze packa, a to jedyne miejsce w packu, z którego plik nie trafi do wygenerowanego projektu.
2. Poprawiony manifest, z Nuxtem 4.7.1 i TypeScriptem 6.0.3.
3. Wkład do `docker-compose.yml`, który wczytuje też `frontend/.env.local`, razem z `.env.example` i `.env.local.example` w katalogu części. Te pliki muszą wejść razem, bo Docker Compose kończy się błędem, gdy pliku z `env_file` nie ma, a generator tworzy `.env.local` tylko z `.env.local.example` [agent, C:100].
4. Gotowe zdania do dokumentów fazy 1 i lista zmian w generatorze, które wprowadzam sam.
5. Sprawdzenie założeń o narzędziach na próbnym projekcie Nuxta w katalogu tymczasowym poza repozytorium. Projekt znika po sprawdzeniu, a do dokumentu trafiają tylko potwierdzone reguły.
6. Usunięcie z mapy standardów (`docs/standards/README.md`, Granice nierozstrzygnięte) dwóch punktów, które wywiad rozstrzygnął: wersji TypeScriptu i miejsca testów integracyjnych. Bez tego agent dostaje sprzeczne polecenia.

## Poza zakresem

- Renderowanie po stronie serwera i serwer Nuxta jako pośrednik do API. Wybrałem SPA, bo pasuje do dokumentów bez zmian i ma najmniej kodu.
- Kod Nuxta, czyli wszystko w `template_packs/frontend_nuxt/template/` poza `.env.example` i `.env.local.example`. Powstanie w następnej inicjatywie.
- Nowe reguły w `docs/standards/`. Seed mówi, że dokument nie trafia do standardów.
- Dopracowanie designu. Zrobią to późniejsze inicjatywy, więc standard ustala tylko narzędzie i sposób pisania stylów, a nie docelowy wygląd ekranów.
- Testy w przeglądarce (Playwright). Koszt to 138 MB silnika i drugie narzędzie testowe. Żaden test nie wykryje przez to, że zbudowana strona nie uruchamia się w przeglądarce, więc sprawdza to review, oglądając ekrany (`standard_review.md`).
- Reszta wkładu compose, czyli healthcheck i usługi testowe. Zależą od `Dockerfile` i skryptów, których jeszcze nie ma, więc powstaną z kodem packa [agent, C:100].
- Zmiany w `generator/`, `docs/phase-1-docs/` i `contracts/`. Agent tylko je opisuje.

## Wymagania funkcjonalne

Standard zapisuje poniższe decyzje jako reguły dla agenta.

### Kierunek

- Pack ma być docelową, łatwo rozszerzalną aplikacją. Wybieram znane technologie, które są dobrą praktyką w dużych projektach, także wtedy, gdy mały szkielet obszedłby się bez nich. To odstępstwo od reguły Biblioteki w `standard_architecture.md`, która wymaga, żeby framework nie wystarczał.

### Wersje

- Nuxt 4.7.1 i TypeScript 6.0.3, przypięte na sztywno. Manifest trzeba poprawić w obu polach.
- Obraz frontendu stoi na Node.js 26. Komendy na hoście działają na każdej wersji, którą wspiera Nuxt, więc 24.18 wystarcza.

### Token i sesja

- Aplikacja działa tylko w przeglądarce (SPA), a przeglądarka woła backend wprost, pod adresem z portem hosta.
- Token leży w `sessionStorage`. Przeżywa odświeżenie strony, nie jest widoczny w innej karcie i znika z zamknięciem karty.
- Po 401 z chronionego endpointu token znika, a użytkownik trafia na logowanie z komunikatem, że sesja wygasła. Po zalogowaniu wraca na stronę, z której wypadł. Adres powrotu prowadzi tylko w obręb aplikacji.
- Po 403 `Inactive user` z `/api/v1/auth/me` token znika, a użytkownik trafia na logowanie z komunikatem, że konto jest nieaktywne. To ta sama ścieżka co przy 401, z innym tekstem.
- Gdy backend nie odpowiada albo zwraca 500, token zostaje, a strona pokazuje komunikat i przycisk ponownej próby. Awaria backendu nikogo nie wylogowuje.
- Po udanej rejestracji użytkownik trafia na logowanie z komunikatem, że konto powstało, i z wpisanym emailem. Aplikacja nie loguje go sama.

### Strony

- `/` to chroniona strona aplikacji, `/login` logowanie, `/register` rejestracja, a każdy inny adres pokazuje stronę 404.
- Strona aplikacji pokazuje email, nazwę użytkownika, jeśli ją podał, i przycisk wylogowania.
- Ochronę deklaruje strona, jedną linią z nazwą strażnika. Niezalogowany trafia na logowanie. O dostępie do danych i tak decyduje backend.
- Interfejs jest po polsku. Teksty stoją w kodzie, bez biblioteki do tłumaczeń.

### Formularze i komunikaty

- Pola sprawdzają schematy Zod 4.6.7, po jednym na formularz. Typ danych formularza wynika ze schematu. Reguły: email (format, najwyżej 254 znaki), hasło (8-128 znaków), nazwa użytkownika (3-64 znaki, jeśli podana).
- Sprawdzenie następuje po wysłaniu formularza. Błędy stoją przy polach, żądanie nie wychodzi, a poprawienie pola usuwa jego błąd.
- Teksty są wspólne dla całej aplikacji:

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

### Wygląd

- Tailwind 4.3.5. Pierwsza wersja packa ma proste, czytelne ekrany, a design dopracują późniejsze inicjatywy.

### Stan aplikacji

- Wspólny stan, w tym dane zalogowanego użytkownika, trzyma Pinia 4.1.0. Token leży w `sessionStorage`.

### Testy

- Testy integracyjne frontend-backend mają osobny cel w makefile i wołają prawdziwy backend na działającym projekcie. `make test` ich nie odpala, więc niczego nie zapisuje w bazie.
- Cel integracyjny nazywa się `test-integration`. Generator odpala go w weryfikacji obok happy path. Sam dopisuję komendę w kroku 10 oraz cel w `4-architektura.md` rozdz. 13.4 i 15 i w KA-EXT-05, a agent daje gotowe zdania.
- Happy path działa bez przeglądarki. Pobiera stronę z kontenera frontendu i sprawdza w niej adres API, rejestruje, loguje i pobiera dane klientem HTTP aplikacji, a potem sprawdza nagłówki CORS dla adresu frontendu.
- Formularze i strony sprawdza `make test` na podstawionych odpowiedziach API.

### Struktura

- Domyślny podział Nuxta 4 na katalogi w `app/`: `components`, `layouts`, `middleware`, `pages`, `plugins`, `stores` i `utils`, a obok nich `schemas` ze schematami Zod i `types` z kształtami z API. `error.vue` pokazuje 404 i nieprzewidziany błąd.
- Testy leżą w `test/unit`, `test/nuxt`, `test/integration` i `test/happy-path`.
- Nowa funkcja dokłada po pliku w istniejących katalogach. Układ ma przejść test rozszerzalności ze `standard_architecture.md`.

### Narzędzia

- `lint`: ESLint z modułem `@nuxt/eslint` i `prettier --check`. `format`: Prettier 3.10.3 z linią do 200 znaków, `eslint-config-prettier` i wtyczką sortującą klasy Tailwinda.
- `security`: osobny przebieg ESLint z `eslint-plugin-security` i zakazem `v-html`. Fałszywy alarm trafia do konfiguracji z powodem.
- Testy stron używają Testing Library, więc szukają po etykiecie, roli i tekście.

### Ustalenia drobne

Zaproponował je agent, a ja zatwierdziłem wszystkie razem.

1. Zalogowany, który wchodzi na `/login` albo `/register`, trafia na `/`.
2. Wylogowanie usuwa token i stan, a potem otwiera `/login`. Nie wysyła żądania, bo kontrakt nie ma takiego endpointu.
3. Puste `username` nie trafia do żądania, bo backend odrzuca pusty tekst.
4. Logowanie sprawdza te same reguły emaila i hasła co rejestracja, bo backend odpowiada 400 także przy logowaniu.
5. Przycisk formularza jest zablokowany, dopóki trwa żądanie, więc podwójne kliknięcie nie wysyła go dwa razy.
6. Żądanie ma limit 10 sekund i nie jest ponawiane automatycznie. Użytkownik ma przycisk ponownej próby.
7. Adres API to `NUXT_PUBLIC_API_BASE_URL` w `.env.local.example` z tokenem `{{BACKEND_PORT}}`. Brak tej zmiennej zatrzymuje start.
8. Projekt serwuje serwer Node z `nuxt build`, a nie pliki statyczne, bo adres API musi być czytany przy starcie. Obraz to `node:26-trixie-slim`, proces działa jako użytkownik `node`.
9. `make run` uruchamia `nuxt dev` na hoście, z `.env.local` i na porcie frontendu z projektu, bo CORS wpuszcza tylko ten adres.
10. Paczki instaluje npm z `package-lock.json`, a wersje są dokładne, bez zakresów.
11. Testy: Vitest 5.1.2, `@nuxt/test-utils` 4.5.0 i happy-dom 21.0.4. Typy: `nuxt typecheck` z `vue-tsc` 3.4.1.
12. `deps` i `deadcode` robi Knip 6.56.0, a `audit` robi `npm audit`.
13. Magazyny Pinii mają styl setup, taki sam jak komponenty.
14. Telemetria Nuxta jest wyłączona w obrazie i w testach.

### Kontener

- Kontener frontendu ma healthcheck i nie czeka na backend. Gdy backend nie wstanie, frontend działa i pokazuje komunikat o braku połączenia.

### Dokument

- `standard_nuxt.md` żyje razem z packiem. Każda następna inicjatywa przy tym packu go czyta, a gdy zmienia regułę, poprawia też plik.
- Dokument mówi agentowi, jak pisać pack. Zasady dla właściciela wygenerowanego projektu opisuje osobno README części, bo `standard_nuxt.md` do projektu nie trafia.
- Dokument nie przepisuje `docs/standards/` ani specyfikacji, tylko do nich odsyła. Przy każdym odstępstwie od standardu podaje jego nazwę i powód.
- Fakt o narzędziu ma źródło albo jest nazwany założeniem do sprawdzenia przebiegiem.

### Port backendu w sieci Dockera

- Każdy pack backend-db słucha w kontenerze na porcie 8000, więc test happy path woła `http://backend:8000`. Regułę dopisuję sam w `4-architektura.md` rozdz. 13.7.2, a agent daje gotowe zdanie.

## Scenariusze: wejście, przebieg, oczekiwany stan na końcu

1. Nowy użytkownik. Rejestruje się, widzi logowanie z wpisanym emailem i komunikatem o utworzonym koncie, loguje się. Na końcu widzi swoje dane z `/api/v1/auth/me`, a token leży w `sessionStorage`.
2. Wygasły token. Użytkownik jest na chronionej stronie, żądanie kończy się 401. Na końcu widzi logowanie z komunikatem o wygasłej sesji, tokena nie ma, a po zalogowaniu wraca na tę samą stronę.
3. Wyłączone konto. Użytkownik z ważnym tokenem odświeża stronę, `/api/v1/auth/me` zwraca 403. Na końcu widzi logowanie z komunikatem o nieaktywnym koncie, tokena nie ma.
4. Wyłączony backend. Użytkownik z tokenem odświeża chronioną stronę i nie ma odpowiedzi. Na końcu widzi komunikat i przycisk ponownej próby, a token zostaje. Po włączeniu backendu przycisk pokazuje stronę bez ponownego logowania.
5. Agent dostaje zadanie zaimplementowania packa. Otwiera `standard_nuxt.md` i nie musi pytać o narzędzie, wersję, adres strony, miejsce pliku ani treść komunikatu. Na końcu jego plan odwołuje się do reguł z dokumentu.
6. Generator z obecnym packiem. Po tej inicjatywie rejestr wczytuje pack bez błędu, a w stagingu powstaje `frontend/.env.local` z podstawionym portem backendu. Budowanie obrazu nadal się nie uda, bo kodu jeszcze nie ma.

## Podważenie własnych założeń

- Czy shape może zawierać wybór narzędzi, skoro `standard_agent_docs.md` każe go trzymać w planie? Tu tak: te wybory są treścią dokumentu, o który prosi seed, a nie sposobem jego napisania. Plan tej inicjatywy opisze strukturę dokumentu i sprawdzenie jego faktów.
- Czy TypeScript 7 z manifestu da się obronić? Nie. Odrzuca go i dokumentacja Nuxta, i zakres wersji parsera, więc sprawdzenie przebiegiem, o którym mówi mapa standardów, nie jest potrzebne do odrzucenia. Przebieg jest potrzebny do potwierdzenia wersji 6, na próbnym projekcie w tej inicjatywie.
- Czy test happy path może działać na samych adresach z hosta? Nie. Testy działają w kontenerze, a tam `localhost:<BACKEND_PORT>` wskazuje na sam kontener testu. Stąd pytanie o port backendu wewnątrz sieci Dockera.
- Czy happy path bez przeglądarki naprawdę musi przepuszczać zepsuty CORS? Nie. Najpierw tak to przedstawiłem, ale nagłówek `Origin` w żądaniu testu i odczyt odpowiedzi wystarczą, żeby to wykryć. Nadal nie wykryje, że strona nie uruchamia się w przeglądarce.
- Czy własna walidacja pól wystarcza? Przy trzech regułach tak, ale kłóci się z kierunkiem, w którym pack używa znanych technologii. Po ponownym pytaniu wygrał Zod.

## Reguły domenowe albo jawne TODO

Reguły użytkownika, pól i odpowiedzi API są w `2-specyfikacja.md` rozdz. 10 i frontend ich nie zmienia.

Do zrobienia po mojej stronie, na podstawie zdań od agenta:

- `4-architektura.md` rozdz. 13.7.2: każdy pack backend-db słucha w kontenerze na porcie 8000.
- `4-architektura.md` rozdz. 13.4 i 15 oraz KA-EXT-05: cel `test-integration` w packu frontendu i jego miejsce w weryfikacji.
- `generator/`: uruchomienie `make test-integration` w kroku 10 i wiersz z tą komendą w zakończeniu README projektu (`generator/settings/readme.py`).

Do sprawdzenia przebiegiem w tej inicjatywie, zanim reguła trafi do dokumentu:

- czy `lint` i `typecheck` działają z TypeScriptem 6.0.3,
- czy `eslint-plugin-security` działa z ESLint 10,
- czy strona serwowana w trybie SPA zawiera adres API z `NUXT_PUBLIC_API_BASE_URL`, bo na tym opiera się sprawdzenie portu w happy path,
- czym Nuxt 4.7 zatrzymuje start przy braku zmiennej,
- jaki status HTTP dostaje nieznany adres w trybie SPA.

## Uwagi o danych, wydajności i bezpieczeństwie

- Cudzy skrypt uruchomiony na stronie odczyta token z `sessionStorage` i może go użyć gdzie indziej, najdłużej do 60 minut od logowania. Akceptuję to ryzyko, wybierając SPA. Ogranicza je zakaz wstawiania danych jako HTML.
- Ciasteczko na `localhost` trafia do każdego portu na tym hoście, więc token w ciasteczku widzą też inne lokalne aplikacje. `localStorage` i `sessionStorage` są osobne dla każdego portu.
- Frontend nie odtworzy reguł backendu co do znaku (tabela rozjazdów w Stanie obecnym), więc 400 po poprawnie wypełnionym formularzu jest zwykłą sytuacją i ma własny komunikat.
- `test-integration` i `happy-path` zakładają konta w bazie działającego projektu. Adresy są z domeny `example.com` i za każdym razem nowe, więc kolejny przebieg nie kończy się odpowiedzią 409.
- Standard nazywa odstępstwa od `standard_architecture.md`: Pinię i Zoda przy małej skali oraz katalogi `schemas` i `types`, których nie ma w konwencji Nuxta.

## Otwarte pytania

Brak.
