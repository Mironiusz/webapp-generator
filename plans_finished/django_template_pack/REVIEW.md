# Review: implementacja template packa Django + PostgreSQL

## 2026-12-24, krok 1: stan bazowy

Plan zaakceptowałem, wołając `thesis-plan-implement`. Przed pierwszą zmianą agent sprawdził:

- `git status --short` niczego nie wypisuje, ostatni commit to `b288b22`.
- Testy generatora i `ruff` w katalogu głównym przechodzą.
- Najnowsze wydania na PyPI są takie same jak w tabeli z kroku 2. PostgreSQL 18.7 jest ostatnią poprawką linii 18, którą wybrałem w wywiadzie. Jest już też nowa linia 19.0, więc zostaje mi do wiadomości.
- Pliki, które cytuje plan, nie zmieniły się od jego daty, a fakty F-1 do F-10 zgadzają się z ich treścią.
- Porty 3000, 3100, 5432, 8000, 15432 i 18000 są wolne.

## 2026-12-24, kroki 2-7: backend i testy

`make full-check` w katalogu packa kończy się kodem 0: 173 testy na PostgreSQL w kontenerze, narzędzia statyczne i skan podatności (K-1).

Agent sprawdził testy, psując kod w kopiach na 74 sposoby. Każda zmiana dała czerwony wynik, a każdy ze 173 testów był czerwony co najmniej raz. Pierwszy przebieg pokazał dwie luki i oba przypadki mają teraz test: poprawny token pod innym schematem niż `Bearer` oraz błąd bazy, który jest tylko przyczyną innego błędu.

- K-4: sprawdzenie przed zapisem zamiast obsługi błędu bazy daje czerwony `test_simultaneous_registrations_create_one_user`.
- K-7: bez formattera czerwony jest `test_failed_save_is_logged_without_row_values`.

Przyporządkowanie do W-2, W-3 i W-4 (K-3):

| Sytuacja                                                 | Test                                                                                             |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| nieznana ścieżka                                         | `test_unknown_path_returns_not_found`                                                            |
| zła metoda, bez tokena i z tokenem                       | `test_wrong_method_without_token_returns_method_not_allowed`, `test_wrong_method_with_token_...` |
| ucięty JSON, lista, `null`, puste body, formularz, tekst | `test_body_other_than_json_object_returns_invalid_data`                                          |
| spacje w haśle i w nazwie użytkownika                    | `test_keeps_spaces_around_password_and_username`, `test_treats_spaces_as_part_of_password`       |
| wartość złego typu                                       | `test_rejects_invalid_email`, `test_rejects_invalid_password`, `test_rejects_invalid_username`   |
| email zapisywany małymi literami                         | `test_stores_email_in_lowercase`, `test_accepts_email_in_any_case`                               |
| hasło 8 i 128 znaków przechodzi, 7 i 129 nie             | `test_accepts_any_password_of_allowed_length`, `test_rejects_invalid_password`                   |
| nazwa 3 i 64 znaki przechodzi, 2 i 65 nie                | `test_accepts_username_of_allowed_length`, `test_rejects_invalid_username`                       |
| email 254 znaki przechodzi, 255 nie                      | `test_accepts_valid_email`, `test_rejects_invalid_email`                                         |
| hasło ze specyfikacji i hasło z samych cyfr albo spacji  | `test_accepts_any_password_of_allowed_length`                                                    |

Czego plan nie przewidział, a agent zdecydował sam:

- Ustawienia tokena nazywają się `JWT_ALGORITHM` i `JWT_LIFETIME`. Nazwy z `ACCESS_TOKEN` bandit zgłaszał jako hasło wpisane w kod. [agent, C:100]
- Formatter zostawia tylko pierwszą linię błędu bazy, a nie usuwa samego `DETAIL`. Wartość pola może mieć nową linię, więc nie widać, gdzie `DETAIL` się kończy. Z logu znikają też `HINT` i `LINE`. [agent, C:100]
- Access log Gunicorna ma własny format bez pola z użytkownikiem. Domyślny format bierze je z nagłówka `Authorization: Basic`, więc zapisałby login. [agent, C:100]
- Host spoza `ALLOWED_HOSTS` dostaje 400 z `Invalid request data`, tak jak inne złe requesty. [agent, C:80]
- `ruff` ma jeszcze jedno poluzowanie, którego nie ma w D-23: `ARG001` dla `tests/**`, tak jak w packu FastAPI, bo pytest podaje fixtury przez nazwę parametru. [agent, C:100]
- Doszedł plik `tests/assertions.py` ze sprawdzeniem odpowiedzi z błędem. [agent, C:100]

## 2026-12-24, kroki 8-11: projekt, baza i README

Zasób `notes` powstał na kopii packa z samych bloków kodu z README. Zmieniły się dwa istniejące pliki, `config/settings.py` i `api/urls.py`, po jednej linii w każdym (K-15). `make full-check` na kopii przechodzi, z 176 testami.

Za pierwszym razem przykład z README nie przeszedł `make lint`: `ruff` wymaga metody `__str__` w modelu, a widok miał nieużywany import. Oba miejsca w README są poprawione, a test powtórzony od zera.

README bazy podaje dwa wyjścia po ponownej generacji: ustawienie nowego hasła w bazie, które zachowuje dane, i `docker compose down -v`. Plan i W-12 mówiły tylko o drugim. [agent, C:100]

## 2026-12-24, kroki 12-16: wygenerowane projekty

| Kryterium | Co było uruchomione                                                             | Wynik                                                                                                      |
| --------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| K-2       | generator z `contracts/`                                                        | przechodzi, a `git status --short contracts` niczego nie wypisuje                                          |
| K-6       | start z `CHANGE_ME`, osobno dla klucza i hasła                                  | kod 1, komunikat ma nazwę zmiennej, a `CHANGE_ME` w nim nie ma                                             |
| K-7       | rejestracja zajętego emaila i odczyt logów                                      | w logu bazy i backendu nie ma adresu, w logu bazy jest nazwa ograniczenia                                  |
| K-10      | `django-pack-porty`: testy obu części, potem dwa razy integracyjne i happy path | wszystko z kodem 0, w bazie 0 kont przed testami backendu i 0 po nich, po `docker compose down` brak usług |
| K-11      | `django-pack-domyslny`: generacja, start, `docker compose down`                 | kod 0, backend i frontend odpowiadają na 8000 i 3000                                                       |
| K-13      | `docker compose port` i `id -un`                                                | trzy porty na `127.0.0.1`, backend działa jako `app`                                                       |
| K-14      | porównanie listy plików i szukanie tokenów portów                               | różnią się tylko `.env`, `.env.local` i `docker-compose.yml`, tokenów nie ma                               |
| K-17      | testy generatora i `django-pack-regresja`                                       | kod 0, poza packiem i inicjatywą nie zmienił się żaden plik                                                |

Przeglądarka i awaria bazy na `django-pack-porty` (K-5, K-12):

| Przejście                              | Wynik                                                                                                  |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| rejestracja, logowanie i dane konta    | te same ekrany co z FastAPI, logowanie działa też z emailem pisanym inną wielkością liter              |
| wylogowanie                            | otwiera się logowanie                                                                                  |
| zajęty email                           | Konto z takim emailem lub nazwą użytkownika już istnieje.                                              |
| złe hasło                              | Nieprawidłowy email lub hasło.                                                                         |
| konto wyłączone w bazie po zalogowaniu | powrót na logowanie z tekstem Konto jest nieaktywne.                                                   |
| zatrzymana baza                        | Wystąpił błąd serwera, `/health` 200 po 0,2 s, `/health/db` 503 po 2,3 s, `/health/ready` 503 po 1,3 s |
| powrót bazy                            | przycisk Spróbuj ponownie pokazuje dane, backend bez restartu                                          |

Trwałość i ponowna generacja (K-9): konto działa po `docker compose down` i `up -d --build`. Po generacji z `--force` usługa `migrate` kończy się kodem 1 z `password authentication failed for user "app"`. Po `\getenv new_password POSTGRES_PASSWORD` i `ALTER USER app PASSWORD :'new_password';` projekt wstaje, a stare konto się loguje. Wariant z `docker compose down -v` też działa i daje pustą bazę.

Komendy z trzech README (K-16), wszystkie z oczekiwanym wynikiem:

- `docker compose`: `up -d --build`, `up -d`, `up -d database`, `stop backend`, `ps -a`, `logs backend`, `logs migrate`, `logs database`, `exec database psql`, `down`, `down -v`
- cztery komendy `curl` z szybkiego sprawdzenia
- `make`: `install`, `lint`, `format`, `typecheck`, `test`, `coverage` (99%), `deadcode`, `deps`, `security`, `audit`, `check`, `full-check`, `migrate`, `run` z przeładowaniem po zmianie pliku
- `python manage.py makemigrations`
- `make test-integration` i `make happy-path` w katalogu `frontend`

README projektu ma punkty z KA-OUT-03 i komendy z KA-TEST-05. Prettier przechodzi, a wyszukiwanie zakazanych znaków niczego nie wypisuje.

## 2026-12-24, krok 17: review

Review zrobiła sesja, która pisała kod, a potem trzech niezależnych reviewerów: kod aplikacji, testy, kontener z dokumentacją.

| Zakres                  | Werdykt                   | Najważniejsze ustalenia                                                                  |
| ----------------------- | ------------------------- | ---------------------------------------------------------------------------------------- |
| sesja, cały pack        | `ready`                   | bez wyciszeń i brakujących docstringów, oba pliki compose różnią się ścieżkami i portami |
| kod aplikacji           | `not ready`               | dwa blokery opisane niżej                                                                |
| testy                   | `ready after minor fixes` | 12 zmian w kodzie, których testy nie wykrywały                                           |
| kontener z dokumentacją | `ready after minor fixes` | nieprawdziwe zdanie o nieznanej zmiennej i instrukcja, której nie dało się wykonać       |

Blokery, oba poprawione i z testem:

- Email z literą, która po zamianie na małą zajmuje dwa znaki, np. `U+0130`, przechodził walidację długości, a baza odrzucała go z odpowiedzią 500. Teraz adres jest zamieniany na małe litery przed sprawdzeniem i dostaje 400.
- JSON zagnieżdżony na 100 000 poziomów dawał 500, bo parser przekraczał limit rekursji. `api/parsers.py` zamienia to na 400.

Pozostałe poprawki:

- Zła metoda daje 405 także z tokenem wyłączonego konta, tak jak mówi tabela z kroku 4.
- `UserManager` nie ma już `get_by_natural_key`, bo adres normalizuje pole serializera. To odstępstwo od kroku 5. [agent, C:100]
- Testy działają z ustawieniem `DEBUG` z aplikacji. Domyślnie pytest-django wyłącza je sam, więc włączony `DEBUG` byłby niewidoczny.
- Doszły testy: nieważny token przy logowaniu i rejestracji, najdłuższe wartości zapisane w bazie, czas życia tokena równy 0, host z konfiguracji, znak NUL, konto założone z kodu. Test dwóch rejestracji zatrzymuje oba wątki tuż przed zapisem, więc wykrywa każde wcześniejsze sprawdzenie.
- README mówi, że literówkę w nazwie zmiennej zgłaszają tylko komendy na hoście, które hosty muszą zostać w `DJANGO_ALLOWED_HOSTS` i jak dopisać ustawienie serwera PostgreSQL. README bazy ma strukturę, rozszerzanie i komendy.
- `.vscode/settings.json` ma końce linii LF.

Po poprawkach: 185 testów i narzędzia zielone, 87 celowych błędów w kodzie wykrytych, przykład `notes` z README przechodzi. Projekty `django-pack-porty` i `django-pack-domyslny` powstały od nowa, a K-2, K-6, K-10 i K-11 przeszły jeszcze raz. Tabeli z przeglądarki agent nie powtarzał, bo poprawki nie dotyczą ekranów, a logowanie i dane konta sprawdza happy path.

Zostaje bez zmian, z powodem:

- Różnice względem FastAPI (W-2), zmierzone na obu projektach. `HEAD /health` daje 200 zamiast 405, bo Django obsługuje `HEAD` wszędzie tam, gdzie `GET`. Adres z ukośnikiem na końcu daje 404 zamiast przekierowania 307. [agent, C:80, kategoria: kontrakt HTTP API]
- Body wysłane w kawałkach, bez `Content-Length`, dostaje 400, a w FastAPI działa. To ograniczenie Django pod WSGI, opisane w README. Przeglądarka, `curl` i klient HTTP frontendu dodają ten nagłówek. [agent, C:80]
- Nagłówek dłuższy niż 8 KB i adres dłuższy niż 4 KB odrzuca Gunicorn, z odpowiedzią 431 i 414 w HTML. Token z tego packa ma ok. 140 znaków. [agent, C:80]
- Odstępstwo D-19 od `standard_logging.md` obejmuje też inne wpisy Django: drugi wpis o odpowiedzi 4xx oraz poziom `ERROR` ze śladem dla obcego hosta i za dużego body. To zachowanie frameworka, a wpis o hoście podaje, co dopisać do konfiguracji. [agent, C:80]
- Usługa `migrate` nie ma w nazwie części, czego chce `standard_naming.md`. Nazywa się tak samo jak w packu FastAPI, a projekt ma zawsze jeden backend. [agent, C:80]
- Czas życia tokena nie ma górnej granicy. Kłopot zaczyna się dopiero przy tysiącach lat. [agent, C:100]

Problem zastany poza zakresem, do sekcji Odłożone w `BACKLOG.md`: pack FastAPI na body z bajtami spoza UTF-8 odpowiada 400 z `There was an error parsing the body`, a kontrakt wymaga `Invalid request data` (KA-API-14).

Werdykt dla całej inicjatywy: `ready`, bez otwartych blokerów (K-18).

## 2026-12-24, krok 18 i zamknięcie

Kontenery, obrazy, wolumeny i sieci z trzech projektów, z packa i z kopii do testów są usunięte. Katalogi `django-pack-porty`, `django-pack-domyslny` i `django-pack-regresja` w `C:\wju\MyProjects` usuwam sam.

Wpisu do `agent_docs/memory/` nie ma, bo to, co warto zapamiętać, jest w README packa i w tym pliku.

Stan: zamknięta, pack jest gotowy, a projekt z packiem Nuxta działa w całości
