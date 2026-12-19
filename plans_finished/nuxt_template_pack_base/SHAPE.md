# Shape: implementacja template packa Nuxta

Stan dokumentu: 2026-12-15, wywiad zamknięty
Regulator: C:100

## Problem

Pack `frontend_nuxt` nie ma kodu. Generator składa więc projekt, w którym katalog `frontend/` zawiera same pliki środowiskowe, i żadna kombinacja ze specyfikacji nie działa. Wymagania są zamknięte w `standard_nuxt.md`. Brakuje implementacji, testów, wkładu do wspólnych plików projektu i dowodu, że całość działa z backendem FastAPI.

## Odbiorca i wyzwalacz

- Osoba, która rozwija wygenerowany projekt. Dostaje działającą aplikację z logowaniem, testy i README, według którego dodaje własne strony.
- Osoba, która uruchamia generator. Pierwszy raz dostaje projekt, który da się uruchomić w całości.
- Wyzwalaczem jest zamknięta inicjatywa `nuxt_template_pack_requirements` i sekcja 3 z `BACKLOG.md`.

## Stan obecny

Wszystko sprawdzone 2026-12-15.

Pack:

- Są w nim `manifest.yaml` z docelowymi wersjami, `standard_nuxt.md`, `contributions/docker-compose.yml` z samą usługą `frontend`, pusty `.env.example` i `.env.local.example` z adresem API.
- Nie ma kodu aplikacji, testów, `Dockerfile`, makefile, README części ani contribution do README.
- Wersje z `standard_nuxt.md` rozdz. 5 są najnowszymi w rejestrze npm. Wyjątkiem są TypeScript (jest 7.0.2) i `@testing-library/dom` (jest 10.4.2), które standard celowo trzyma niżej.

Generator:

- Kroki 1-4 i 11-14 działają, a kroki 5-10 tylko piszą do logu (`generator/pipeline/pipeline.py`). Generator składa więc projekt, ale go nie uruchamia i nie testuje. Dlatego seed zostawia sprawdzenie agentowi.
- Plik konfiguracyjny podaje się argumentem: `python main.py <plik>`. Sztuczki z podmianą ścieżki z poprzedniej inicjatywy nie są potrzebne.
- Testy generatora przechodzą. Równolegle zmieniam w nim CLI, a zmiany nie są zacommitowane.
- Deweloperskiego `docker-compose.yml` z katalogu części generator nie kopiuje do projektu (`generator/planning/planner.py`, `EXCLUDED_FULL_FILES`).

Reszta repozytorium:

- Punkty 1-9 z `AUTHOR_CHANGES.md` poprzedniej inicjatywy są już w dokumentach fazy 1. Punktu 10 nie ma: zakończenie README projektu w `generator/settings/readme.py` nie wymienia `make test-integration`, a wymaga tego KA-TEST-05.
- `contracts/` jest puste, więc testów kontraktu HTTP API nie da się jeszcze odpalić.
- Pack FastAPI jest gotowy, ma `make test`, migracje i healthcheck. Jest wzorem dla układu README, makefile i contributions.

## Przyczyna źródłowa i historia łatek

nie dotyczy: nowa funkcjonalność

## Najmniejszy sensowny zakres

1. Kod packa w `template_packs/frontend_nuxt/template/frontend/`, zgodny z `standard_nuxt.md`.
2. Testy jednostkowe, testy stron, testy integracyjne i happy path.
3. Narzędzia i makefile z celami, których wymagają `standard_code_quality.md` i `4-architektura.md` rozdz. 13.4.
4. Obraz i deweloperski `docker-compose.yml`.
5. Contributions: pełny wkład do `docker-compose.yml` z healthcheckiem i usługą testową oraz wkład do README projektu.
6. README części.
7. Test rozszerzalności z zasobem `notes`, na kopii poza repozytorium (`standard_architecture.md`).
8. Dwa projekty wygenerowane zwykłym wywołaniem generatora i sprawdzone razem z backendem FastAPI.
9. Poprawki w `standard_nuxt.md` tam, gdzie ten wywiad albo implementacja zmieni regułę. Wymaga tego sam dokument (rozdz. 1).

## Poza zakresem

- Pack Django i kombinacja z nim.
- Kroki 5-10 generatora i testy kontraktu w `contracts/`. Robię je sam.
- Poprawki w generatorze, w packu FastAPI i w dokumentach fazy 1. Gdy sprawdzenie projektu pokaże tam błąd, agent zatrzymuje się i opisuje potrzebną zmianę (`CLAUDE.md`, Granica autorstwa).
- Dopracowany design, biblioteka komponentów, motyw i własne kolory (`standard_nuxt.md` rozdz. 14).
- Testy w przeglądarce. Ekrany ogląda agent przy review (`standard_nuxt.md` rozdz. 15).
- Cel `coverage`, który ma pack FastAPI. Nie ma go na liście komend w `standard_nuxt.md` rozdz. 6, a wymagałby nowej paczki.
- Odhaczenie pozycji w `BACKLOG.md`. Robię to sam.

## Wymagania funkcjonalne

1. Aplikacja zachowuje się tak, jak opisuje `standard_nuxt.md` rozdz. 8-13: start i konfiguracja, klient HTTP, sesja, strony, formularze i komunikaty.
2. `make full-check` przechodzi w katalogu części bez generatora.
3. `make test-integration` i `make happy-path` przechodzą na wygenerowanym projekcie, a happy path dwa razy pod rząd.
4. README części i wkład do README projektu mają układ taki jak w packu FastAPI. Opisują tylko lokalne uruchomienie i rozwijanie projektu.
5. Każda komenda z README jest uruchomiona przed oddaniem.
6. Wylogowanie to przycisk w pasku wspólnym dla wszystkich chronionych stron. Widać go przy danych, przy ładowaniu i przy błędzie, więc z trwałej awarii da się wyjść bez zamykania karty. Na `/` nie ma osobnego przycisku.
7. Pole hasła ma przycisk, który pokazuje wpisany tekst, na rejestracji i na logowaniu. Nie ma drugiego pola z powtórzonym hasłem ani nowej reguły.
8. Logowanie i rejestracja mają linki do siebie nawzajem. Linki nie przenoszą adresu powrotu, więc po drodze przez rejestrację użytkownik ląduje na `/`.
9. Część ma katalog `.vscode/` z polecanymi rozszerzeniami i formatowaniem przy zapisie, tak jak pack FastAPI.
10. Manifest zostaje przy wersji 0.0.1 i poziomie alpha, tak jak gotowy pack FastAPI. Oba packi podniosę razem, gdy generator zacznie je weryfikować.

### Ekrany

Logowanie i rejestracja to wąska karta na środku jasnoszarego tła. Chronione strony mają u góry pasek z nazwą aplikacji i wylogowaniem. Kolory są domyślne z Tailwinda.

| Ekran       | Teksty                                                                                                          |
| ----------- | --------------------------------------------------------------------------------------------------------------- |
| `/login`    | Logowanie; Email; Hasło; Pokaż; Zaloguj się; Nie masz konta? Zarejestruj się                                    |
| `/register` | Rejestracja; Email; Nazwa użytkownika (opcjonalnie); Hasło; Pokaż; Zarejestruj się; Masz już konto? Zaloguj się |
| pasek       | Aplikacja; Wyloguj się                                                                                          |
| `/`         | Twoje konto; Email: adres; Nazwa użytkownika: nazwa, tylko jeśli użytkownik ją podał                            |
| 404         | Nie ma takiej strony.; Wróć na stronę główną                                                                    |

- Przy odsłoniętym haśle przycisk ma tekst Ukryj. [agent, C:100]
- Karta przeglądarki ma tytuł strony i nazwę aplikacji: Logowanie - Aplikacja, Rejestracja - Aplikacja, Twoje konto - Aplikacja. Strona 404 ma tytuł Nie ma takiej strony - Aplikacja. [agent, C:100 dla strony 404]
- Aplikacja nie ma własnej ikony. Doda ją inicjatywa od designu.
- Komunikaty są w `standard_nuxt.md` rozdz. 13, a teksty ładowania i ponownej próby w rozdz. 17.

### Przebieg implementacji

Implementacja ma trzy przystanki. Po każdym agent staje, a ja przeglądam zmiany i commituję. Uwagi wchodzą przed następnym etapem.

1. Szkielet, narzędzia z makefile i klient HTTP.
2. Ekrany, sesja i testy.
3. Obraz, contributions, README i sprawdzenie na wygenerowanych projektach.

Po trzecim etapie idą dwa review: `thesis-dod-review` w sesji, która pisała kod, a potem niezależny agent `thesis-dod-reviewer`, osobno dla kodu aplikacji, testów oraz kontenera z dokumentacją.

### Sprawdzenie na wygenerowanych projektach

Oba projekty powstają przez `python main.py <plik>`, z packami `frontend_nuxt` i `backend_fastapi_sqlite`.

1. Porty 3100 i 18000: wszystkie testy obu części, `make test-integration`, `make happy-path` dwa razy i przejście aplikacji w przeglądarce. Ten projekt wykrywa port wpisany na sztywno, bo domyślne porty hosta są takie same jak porty w kontenerach.
2. Konfiguracja bez portów, czyli 3000 i 8000: start, `make test-integration` i `make happy-path`.

Projekty powstają w `C:\wju\MyProjects`, w dwóch nowych katalogach. Istniejącego `projekt_testowy` agent nie rusza. Pierwszy projekt zostaje uruchomiony na trzecim przystanku, żebym sam go przeklikał. Potem agent usuwa kontenery, obrazy i wolumeny obu projektów, a katalogi usuwam ja, bo hook nie pozwala agentowi kasować plików `.env`.

## Scenariusze: wejście, przebieg, oczekiwany stan na końcu

1. Nowy użytkownik. Otwiera `/`, trafia na logowanie, przechodzi do rejestracji, zakłada konto, wraca na logowanie z wpisanym emailem i loguje się. Na końcu widzi swoje dane na `/`.
2. Osoba z wygenerowanym projektem. Uruchamia `docker compose up -d --build`, otwiera adres frontendu z głównego `.env` i przechodzi scenariusz 1 bez zmiany żadnego pliku.
3. Wyłączony backend. Zalogowany odświeża `/` i widzi brak połączenia, przycisk ponownej próby i wylogowanie. Po włączeniu backendu ponowna próba pokazuje jego dane, bez ponownego logowania. Wylogowanie działa także wtedy, gdy backend nie odpowiada.
4. Osoba, która rozwija projekt. Dodaje stronę `/notes` według README części i nie zmienia żadnego istniejącego pliku.

## Podważenie własnych założeń

- Czy skoro standard jest zamknięty, wywiad jest potrzebny? Tak. Przejście po regułach scenariusz po scenariuszu pokazało miejsca, o których dokument milczy: wyjście z sesji przy trwałej awarii, literówkę w haśle przy rejestracji i przejścia między logowaniem a rejestracją.
- Czy zielony generator znaczy, że projekt działa? Nie. Kroki 5-10 niczego dziś nie sprawdzają, więc kod wyjścia 0 mówi tylko, że pliki powstały.
- Czy testy integracyjne i happy path wystarczą za dowód zgodności z FastAPI? Nie w pełni. Nie pokażą ekranów ani nieaktywnego konta, bo konta nie da się wyłączyć przez API. Do tego trzeba przejść aplikację w przeglądarce i wyłączyć konto w bazie wygenerowanego projektu.
- Czy token na pewno jest tylko w jednej karcie? Nie zawsze. Przeglądarka, która duplikuje kartę, kopiuje też `sessionStorage`, więc wylogowanie w jednej nie wylogowuje kopii. Decyzji to nie zmienia, bo backend i tak nie unieważnia tokenów.

## Reguły domenowe albo jawne TODO

Reguły pól, odpowiedzi API i sesji są w `2-specyfikacja.md` rozdz. 10 i w `standard_nuxt.md` rozdz. 9-13. Odpowiedzi z wywiadu zmieniają w `standard_nuxt.md`:

- rozdz. 7, 10 i 11: wylogowanie jest w pasku wspólnym dla chronionych stron, a nie na `/`,
- rozdz. 12: pole hasła ma przycisk pokazujący tekst,
- rozdz. 11: linki między logowaniem a rejestracją gubią adres powrotu, a strony mają tytuły i teksty z sekcji Ekrany.

Do zrobienia po mojej stronie, zanim agent wygeneruje projekt do sprawdzenia: `make test-integration` w zakończeniu README w `generator/settings/readme.py`, tekstem z `AUTHOR_CHANGES.md` poprzedniej inicjatywy, punkt 10. Agent przed generacją sprawdza, czy zmiana już jest, a jeśli nie, pyta.

## Uwagi o danych, wydajności i bezpieczeństwie

- `make test-integration` i `make happy-path` zakładają konta w bazie działającego projektu, z adresami w domenie `example.com`.
- Wygenerowane projekty mają prawdziwe, wylosowane sekrety w `.env`. Powstają poza repozytorium, a agent nie otwiera tych plików.
- Przed implementacją agent odpala `npm audit` na docelowym zestawie paczek. Podatność bez poprawionej wersji wraca do mnie (`standard_security.md`, Skany).

## Otwarte pytania

Brak.
