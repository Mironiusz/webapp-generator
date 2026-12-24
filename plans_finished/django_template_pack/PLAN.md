# Plan: implementacja template packa Django + PostgreSQL

Stan dokumentu: 2026-12-24

## Cel

Pack `backend_django_postgres` dostaje aplikację, testy, obraz, część `database`, contributions i README, a projekt wygenerowany z packiem Nuxta działa w całości. Zakres i kryteria są w `PRD.md`, a odpowiedzi z wywiadu w `SHAPE.md`. Plan podaje to, czego te dokumenty nie rozstrzygają: pliki, biblioteki, kolejność i sposób sprawdzenia.

## Fakty

Wszystkie ustalenia są z 2026-12-24. Dokumentację Django agent czytał w wersji 6.1, spod adresu `docs.djangoproject.com/en/6.1/`, dalej jako `django:<strona>`.

### Repozytorium i generator

- F-1. Pack ma manifest, pusty `contributions/docker-compose.yml` i po jednym `.gitkeep` w `template/backend/` i `template/database/`. Generator kopiuje wszystkie pliki części widziane przez gita, więc `.gitkeep` trafiłby do projektu. Źródło: `git ls-files template_packs/backend_django_postgres`, `generator/planning/planner.py:18`.
- F-2. Deweloperski `docker-compose.yml` części nie trafia do projektu, a w `contributions/` mogą leżeć tylko `docker-compose.yml` i `README.md`. Źródło: `generator/planning/planner.py:57`, `4-architektura.md` rozdz. 11.5.
- F-3. Contribution musi mieć usługę o nazwie każdej części packa, czyli `backend` i `database`. W roocie wolno mieć tylko `services`, `volumes`, `networks` i klucze `x-`. Źródło: `4-architektura.md` rozdz. 14.3, `generator/pipeline/steps/step_4.py:80`.
- F-4. Generator czeka na zdrowy backend 120 sekund i przyjmuje tylko stany `running healthy 0` i `running starting 0`. Źródło: `generator/pipeline/steps/step_7.py:22`, `generator/settings/config.py:24`.
- F-5. Testy z `contracts/` wołają backend pod `127.0.0.1`, a testy packa Nuxta pod `backend:8000`. Django odrzuca hosta spoza `ALLOWED_HOSTS`, więc oba muszą na niej być. Źródło: `generator/pipeline/steps/step_8.py:22`, `template_packs/frontend_nuxt/contributions/docker-compose.yml`.
- F-6. `make test` dostaje od generatora nazwę projektu w `COMPOSE_PROJECT_NAME`, a sprzątanie obejmuje usługi ze wszystkich profili. Druga usługa testowa nie wymaga więc zmian w generatorze. Źródło: `generator/common/make.py:16`, `generator/common/compose.py:25`.
- F-7. Sekret ma w całym projekcie co najmniej 32 znaki. Źródło: `2-specyfikacja.md`, zasady zmiennych środowiskowych, `generator/common/schema.py:9`.
- F-8. Klient HTTP Nuxta czeka na odpowiedź 10 sekund. Źródło: `template_packs/frontend_nuxt/template/frontend/app/plugins/api.ts:1`.
- F-9. Przy 500 pack FastAPI nie wysyła nagłówka CORS, a zmianę pliku env widać dopiero po `docker compose up -d`, nie po `restart`. Źródło: `plans_finished/nuxt_template_pack_base/REVIEW.md`, P-46 i P-47.
- F-10. Hook blokuje kasowanie i wypisywanie plików `.env` oraz komendy powłoki z tekstem rekursywnego kasowania, także w treści `Dockerfile`. Takie pliki zapisuje się narzędziem do edycji. Źródło: `.claude/hooks/block_dangerous_commands.py`, zablokowana komenda z tej sesji.

### Wersje

- F-11. Najnowsze wydania są w tabeli w kroku 2. Źródło: PyPI. Django 6.1.4 łata 7 podatności, w tym SQL injection. Następne wydanie, 6.1.5, jest zapowiedziane na 2027-01-05. Źródło: `django:releases/6.1.4/` i `releases/6.1.5/` w wersji `dev` dokumentacji.
- F-12. `django-cors-headers` 4.9.0 i `pytest-django` 4.14.0 deklarują wsparcie do Django 6.0. Źródło: klasyfikatory na PyPI. Na 6.1.4 oba działały w prototypie.
- F-13. Obraz `postgres:18.7-trixie` trzyma dane w wolumenie `/var/lib/postgresql`, inaczej niż wersje przed 18. Źródło: `docker image inspect`. Hasło ustawia tylko przy pustym katalogu danych. Źródło: opis obrazu `postgres` na Docker Hub.

### Django i biblioteki

- F-14. Własny model użytkownika musi być w pierwszej migracji. Źródło: `django:topics/auth/customizing/`.
- F-15. Domyślny hasher to PBKDF2, a Argon2 wymaga osobnej biblioteki. Źródło: `django:topics/auth/passwords/`.
- F-16. `ModelBackend` traktuje wyłączone konto jak złe hasło, a `AllowAllUsersModelBackend` je przepuszcza. Oba liczą hash także dla nieznanego emaila i oba wymagają `django.contrib.auth` w `INSTALLED_APPS`. Źródło: `django/contrib/auth/backends.py` w 6.1.4, `django:ref/contrib/auth/`.
- F-17. `IntegrityError` łapie się poza blokiem `atomic()`. Źródło: `django:topics/db/transactions/`.
- F-18. `runserver` nie nadaje się na produkcję, a dokumentacja Django opisuje uruchomienie przez Gunicorna. Źródło: `django:ref/django-admin/`, `django:howto/deployment/wsgi/gunicorn/`.
- F-19. `startapp` tworzy aplikację w bieżącym katalogu, czyli obok `manage.py`. Źródło: `django:ref/django-admin/`.
- F-20. `CharField` z DRF domyślnie obcina spacje i zamienia liczbę na tekst. Źródło: `rest_framework/fields.py:718` w 3.18.3.
- F-21. PostgreSQL dopisuje do błędu wartości pól w części `DETAIL`, a do logu także całe zapytanie. Wyłączają to `log_error_verbosity=terse` i `log_min_error_statement=panic`. Źródło: dokumentacja PostgreSQL 18, Error Reporting and Logging.

### Prototyp z tej sesji

Prototyp stał w katalogu tymczasowym, z zestawem z kroku 2 i PostgreSQL 18.7 w Dockerze. Kontenery, obrazy i wolumeny po nim są usunięte.

- P-1. Wszystkie 40 testów z `contracts/` przechodzi. Osiem równoległych rejestracji tego samego emaila daje jedno 201 i siedem 409.
- P-2. Klasa uwierzytelniania nie może importować modułu, który sięga po `rest_framework.views`, bo Django nie wstaje przez import w kółko. Klasy błędów i handlery stoją więc w osobnych plikach.
- P-3. DRF sprawdza token przed metodą, więc `POST /api/v1/auth/me` bez tokena daje 401 zamiast 405. Porównanie metody z `allowed_methods` widoku we wspólnym handlerze daje 405.
- P-4. DRF nie dodaje `WWW-Authenticate` do 401 z widoku bez uwierzytelniania, czyli przy złym haśle. Nagłówek ustawia wspólny handler.
- P-5. `CorsMiddleware` na początku listy dodaje nagłówek także do 404 i do 500.
- P-6. `connect_timeout` w psycopg wynosi najmniej 2 sekundy (`psycopg/conninfo.py:147` w 3.3.11) i nie obejmuje DNS-u. Zatrzymana baza daje odpowiedź po 3,8 s, a z `dns_opt` ustawionym na `timeout:1` i `attempts:1` po 2,1 s. Zawieszona baza daje ją po 2,1 s. Po powrocie bazy backend działa bez restartu.
- P-7. Ustawienia z F-21 działają: po zajętym emailu w logu bazy jest tylko nazwa ograniczenia. W logu backendu `DETAIL` usuwa własny formatter, a ślad wyjątku i komunikat główny zostają.
- P-8. Start z `CHANGE_ME` kończy się błędem z nazwą zmiennej małymi literami, np. `django_secret_key`, osobno dla klucza i hasła, bez wartości. Zmienna procesu wygrywa z `.env.local`, a ten z `.env`. Nieznana nazwa w pliku env też zatrzymuje start.
- P-9. `docker compose run backend-test` zostawia po sobie działającą `database-test`. Wyrażenie `(testy && sprzątanie) || (sprzątanie && exit 1)` usuwa ją i zachowuje błąd testów, gdy make korzysta z `sh` i gdy korzysta z `cmd`.
- P-10. Migracje cofają się do zera i wykonują ponownie w teście. Test z bazą pod złym portem dostaje 503 w health i 500 przy logowaniu, bez atrapy bazy.
- P-11. Inne hasło przy starym wolumenie zatrzymuje usługę `migrate` komunikatem `password authentication failed for user "app"`. Konta przeżywają `docker compose down` i ponowne zbudowanie.
- P-12. Gunicorn 27 próbuje utworzyć gniazdo sterujące w katalogu domowym, którego użytkownik `app` nie ma, i zapisuje błąd. Wyłącza to `--no-control-socket`.
- P-13. `ruff`, `mypy` w trybie strict, `vulture`, `deptry` i `bandit` nie zgłaszają niczego w kodzie aplikacji o układzie z F-19, z konfiguracją, która nie wymienia aplikacji po nazwie. `pip-audit` zgłosił tylko `pip` 26.1.2 z lokalnego środowiska, poprawiony w 26.2.
- P-14. Logowanie trwa 0,15 s, tak samo dla złego hasła i nieznanego emaila.

## Miejsce poprawki

nie dotyczy: nowa funkcjonalność

## Decyzje

### Moje odpowiedzi z 2026-12-24

- D-1. Zmienne środowiskowe czyta `pydantic-settings`. Samo Django nie wczytuje plików env, a `django-environ` przy złej liczbie pokazuje wartość i nie podaje nazwy zmiennej.
- D-2. CORS robi `django-cors-headers`, mimo że nie deklaruje jeszcze Django 6.1 (F-12). Pilnują tego testy packa.
- D-3. Hasła hashuje domyślny w Django PBKDF2, bez dodatkowej zależności.
- D-4. Wersje narzędzi są najnowsze z 2026-12-24, a nie takie jak w packu FastAPI.

### Decyzje agenta

Zależności i wersje:

- D-5. Aplikację uruchamia Gunicorn (F-18): 2 procesy po 4 wątki, żeby jedno żądanie czekające na bazę nie blokowało `/health`. [agent, C:80, kategoria: zależności i wersje]
- D-6. Sterownikiem jest `psycopg[binary]`, bo ma w sobie bibliotekę klienta PostgreSQL. Obraz nie potrzebuje kompilatora, a na Windowsie `make run` działa bez instalowania PostgreSQL. [agent, C:80, kategoria: zależności i wersje]

Dane i token:

- D-7. `User` dziedziczy z `AbstractBaseUser`. Kolumny to `id`, `password`, `email`, `username`, `is_active`, `created_at` i `updated_at`. Kolumna `last_login` wypada, bo nikt by jej nie wypełniał. [agent, C:80, kategoria: kontrakt danych i migracje]
- D-8. `INSTALLED_APPS` ma `django.contrib.auth` i `contenttypes`, a logowanie idzie przez `authenticate()` z `AllowAllUsersModelBackend` (F-16). Pack nie ma wtedy własnego kodu, który ukrywa istnienie konta, a wyłączone konto daje 403. Ceną są puste tabele techniczne, na które pozwala KA-DATA-04. [agent, C:80, kategoria: kontrakt danych i migracje]
- D-9. Token ma tylko `sub`, `iat` i `exp`. Algorytm HS256 stoi w `settings.py`, a czas życia w `ACCESS_TOKEN_LIFETIME_MINUTES`. [agent, C:80, kategoria: token i sesja użytkownika]

Konfiguracja, wszystko z kategorii sekrety i pliki środowiskowe:

- D-10. Zmienne backendu, bez innych: [agent, C:80]

| Zmienna                         | Plik                 | Domyślnie                     |
| ------------------------------- | -------------------- | ----------------------------- |
| `DJANGO_SECRET_KEY`             | `.env`               | brak, co najmniej 32 znaki    |
| `POSTGRES_PASSWORD`             | `.env` obu części    | brak, co najmniej 32 znaki    |
| `POSTGRES_HOST`                 | `.env.local.example` | `127.0.0.1`                   |
| `POSTGRES_PORT`                 | `.env.local.example` | `5432`, w pliku token portu   |
| `CORS_ALLOWED_ORIGINS`          | `.env.local.example` | pusta lista, w pliku token    |
| `ACCESS_TOKEN_LIFETIME_MINUTES` | `.env.local.example` | `60`                          |
| `DJANGO_ALLOWED_HOSTS`          | tylko opis w README  | `localhost,127.0.0.1,backend` |
| `DJANGO_LOG_LEVEL`              | tylko opis w README  | `INFO`                        |

- D-11. Listy podaje się jako JSON, tak jak w packu FastAPI. Compose nadpisuje host i port bazy na `database` i `5432`, a wartości z pliku służą do pracy bez Dockera. Nazwa bazy i użytkownik to stałe `app`, wpisane w compose i w `settings.py`. [agent, C:80]
- D-12. `DEBUG` jest zawsze `False`, także przy `make run`. Strona błędu z trybu debugowania łamie format z kontraktu i pokazuje konfigurację, a przeładowanie kodu działa bez niej. [agent, C:80]

Układ kodu:

- D-13. Aplikacje `users` i `health` leżą obok `manage.py` (F-19), a ustawienia w `config/`. Wspólne rzeczy z API, czyli błędy, handlery i pola, są w pakiecie `api/`, bo korzysta z nich każda aplikacja. Testy są w `tests/unit/` i `tests/integration/`, żeby obraz aplikacji dało się zbudować bez nich. [agent, C:80]
- D-14. Dockerfile, makefile i konfiguracja narzędzi nie wymieniają aplikacji po nazwie. Nowy zasób rejestruje się wtedy tylko w `config/settings.py` i `api/urls.py`. Testy usuwa z obrazu osobny etap `source`. [agent, C:80]
- D-15. Logika zwraca błędy, które dziedziczą z `APIException`. To natywna klasa DRF, która sama niesie kod i treść, więc pack nie ma drugiej hierarchii. [agent, C:80]
- D-16. Uprawnieniem domyślnym jest `IsAuthenticated`. Publiczny widok zaznacza to jawnie i nie czyta tokena, więc zapomniane ustawienie zamyka endpoint, zamiast go otwierać. [agent, C:80]
- D-17. Stan migracji dla `/health/ready` podaje `MigrationExecutor`, ta sama klasa, z której korzysta `migrate`. Dokumentacja jej nie opisuje, ale komenda `migrate --check` w środku procesu serwera wymagałaby łapania `SystemExit`. [agent, C:80]

Logi, wszystko z kategorii dane osobowe i hasła:

- D-18. Baza dostaje w compose ustawienia z F-21, a backend formatter z P-7. [agent, C:80]
- D-19. Przy niedostępnej bazie health zapisuje powód, a Django dopisuje własny wpis o odpowiedzi 503, już bez powodu. `standard_logging.md` chce jednego wpisu na błąd. Wpisu Django agent nie wycisza, bo ten sam logger zapisuje ślad każdego błędu 500. [agent, C:80, odstępstwo od `standard_logging.md`]

Docker, wszystko z kategorii format template packa:

- D-20. Testy mają osobną bazę `database-test` z profilem `test`, danymi w pamięci i zmyślonym hasłem. Druga baza na serwerze projektu wymagałaby prawdziwego hasła i działającego projektu. [agent, C:80]
- D-21. `backend` dostaje `dns_opt` z P-6. Healthcheck czeka 4 s na odpowiedź, a compose 5 s na healthcheck, więc `/health/ready` zdąży zwrócić 503. Pozostałe czasy są takie jak w packu FastAPI. [agent, C:80]
- D-22. Healthcheck bazy to `pg_isready -h 127.0.0.1`. Przy pierwszym starcie obraz uruchamia tymczasowy serwer, który słucha tylko na gnieździe, więc sprawdzenie bez adresu przepuściłoby migracje za wcześnie. [agent, C:80]

Konfiguracja narzędzi:

- D-23. Wzorem jest `pyproject.toml` packa FastAPI. Zaostrzenia: złożoność 10, reguły `DJ` i `E501`. Poluzowania, każde z powodem: [agent, C:80]
  - `ruff`: `RUF012` w migracjach, bo tak je zapisuje Django; `ARG001` w `api/error_handlers.py`, bo Django przekazuje `exception` po nazwie; `E402` i `F403` w `tests/settings.py`, bo ustawienia testów nadpisują środowisko przed importem ustawień aplikacji.
  - `vulture`: migracje i nazwy, które czyta Django albo DRF.
  - `deptry`: `django-cors-headers` i `gunicorn`, wskazane w ustawieniach i w Dockerfile tekstem, a nie importem.

Przebieg i różnica względem FastAPI:

- D-24. Projekty nazywają się `django-pack-porty`, `django-pack-domyslny` i `django-pack-regresja`. Ich konfiguracje leżą w katalogu tymczasowym. Po poprawce w packu projekt powstaje od nowa z `--force`, po wcześniejszym `docker compose down`. [agent, C:80]
- D-25. `agent_docs/memory/` dostaje wpis tylko wtedy, gdy implementacja pokaże coś, czego nie ma w README ani w tym planie. K-17 dopuszcza zmiany tylko w packu i w inicjatywie, więc agent pokazuje mi treść i czeka na zgodę. [agent, C:80]
- D-26. Żądanie, które przyjmuje wyłącznie `text/html`, dostaje 406 w formacie z kontraktu, a FastAPI odpowiada na nie 200. Zostaje zachowanie DRF, bo przeglądarka, `curl` i Nuxt przyjmują każdy typ, a W-2 tego przypadku nie wymienia. [agent, C:80, kategoria: kontrakt HTTP API]

## Zakres zmian

Ścieżki bez początku są względem `template_packs/backend_django_postgres/template/backend/`. Każda funkcja, klasa i metoda ma docstring po polsku. Każdy test jest raz czerwony: przed kodem albo po jego chwilowym zepsuciu.

### Etap 1. Backend i testy

Krok 1. Stan bazowy. Wyjście: pierwszy wpis w `REVIEW.md` z `git status --short`, wynikiem testów generatora i porównaniem wersji z tabelą niżej. Nowa podatność albo nowsze wydanie Django lub PostgreSQL wraca do mnie.

Krok 2. Manifest, szkielet i narzędzia.

- `manifest.yaml`: Django 6.1.4, PostgreSQL 18.7, `backend: ["DJANGO_SECRET_KEY", "POSTGRES_PASSWORD"]`. Oba `.gitkeep` znikają (F-1).
- `pyproject.toml`: konfiguracja z D-23 i wersje z tabeli.
- `makefile`: te same cele co w packu FastAPI. `test` i `coverage` sprzątają bazę testową wyrażeniem z P-9. `migrate` i `run` wołają `manage.py`.
- `.gitignore`, `.gitattributes`, `.vscode/`: jak w packu FastAPI. `.dockerignore` wymienia to, co ma zostać poza obrazem, razem z `.env*`.
- `.env.example` i `.env.local.example`: D-10.

| Aplikacja             | Wersja | Narzędzie                     | Wersja        |
| --------------------- | ------ | ----------------------------- | ------------- |
| `Django`              | 6.1.4  | `ruff`                        | 0.17.8        |
| `djangorestframework` | 3.18.3 | `mypy`                        | 2.5.0         |
| `django-cors-headers` | 4.9.0  | `django-stubs`                | 6.1.3         |
| `psycopg[binary]`     | 3.3.11 | `djangorestframework-stubs`   | 3.18.2        |
| `PyJWT`               | 2.15.1 | `pytest`                      | 9.2.0         |
| `pydantic`            | 2.14.4 | `pytest-django`, `pytest-cov` | 4.14.0, 7.1.0 |
| `pydantic-settings`   | 2.16.4 | `bandit`, `deptry`            | 1.9.4, 0.25.1 |
| `gunicorn`            | 27.0.1 | `vulture`, `pip-audit`        | 2.16, 2.10.1  |

Krok 3. Ustawienia. Wejście: D-10 do D-12, D-16, D-18.

- `manage.py`, `config/wsgi.py`: standardowe pliki Django. `asgi.py` nie powstaje, bo nic go nie używa.
- `config/environment.py`: klasa `Environment`, jedyne miejsce, które czyta środowisko. Nieznany klucz w pliku env jest błędem, a komunikat nie pokazuje wartości.
- `config/settings.py`: ustawienia Django budowane z `Environment`. Middleware w kolejności CORS, `SecurityMiddleware`, `CommonMiddleware`. Baza z `connect_timeout` 2 s i bez trzymania połączeń między żądaniami, dzięki czemu powrót bazy nie wymaga restartu. DRF przyjmuje i zwraca tylko JSON, a `DEFAULT_METADATA_CLASS` i `URL_FORMAT_OVERRIDE` mają `None`.
- `config/logging.py`: `DatabaseSafeFormatter`, który ze śladu wyjątku usuwa `DETAIL` każdego błędu bazy w łańcuchu przyczyn.
- `config/urls.py`: `health`, `api/v1/` i handlery 400, 404 i 500.

Krok 4. Wspólna część API. Wejście: P-2 do P-4, D-15.

- `api/exceptions.py`: `ApplicationError`, bazowa klasa błędów aplikacji. Nie importuje widoków DRF.
- `api/error_handlers.py`: `handle_api_error` dla błędów z widoków oraz `handle_bad_request`, `handle_not_found` i `handle_server_error` dla błędów spoza nich.
- `api/fields.py`: `StrictCharField` i `StrictEmailField`, które odrzucają wartość innego typu i nie obcinają spacji (F-20).
- `api/urls.py`: lista adresów aplikacji pod `/api/v1/`.

| Błąd                                          | Odpowiedź                                             |
| --------------------------------------------- | ----------------------------------------------------- |
| metoda, której widok nie ma, także bez tokena | 405 `Method Not Allowed`                              |
| błąd aplikacji                                | kod i treść z klasy                                   |
| walidacja, zły JSON, inny typ body            | 400 `Invalid request data`, w logu same nazwy pól     |
| brak tokena albo zły token                    | 401 `Not authenticated`                               |
| inny błąd DRF                                 | jego kod i standardowa nazwa statusu, np. `Not Found` |
| nieobsłużony wyjątek                          | 500 `Internal server error`, ślad w logu              |

Każde 401 dostaje `WWW-Authenticate: Bearer` w jednym miejscu.

Krok 5. Użytkownik.

- `users/models.py`: `User` (D-7) i `UserManager` z `normalize_email`, które zapisuje cały adres małymi literami, `get_by_natural_key` i `create_user`.
- `users/migrations/0001_initial.py`: z `makemigrations`, sformatowana ruffem.
- `users/exceptions.py`: `UserAlreadyExistsError`, `InvalidCredentialsError`, `InactiveUserError`.
- `users/services.py`: `register_user` zamienia na 409 tylko naruszenie unikalności, a każdy inny błąd zapisu puszcza dalej (F-17). `authenticate_user` robi D-8.
- `users/tokens.py`: `create_access_token` i `read_user_id`.
- `users/authentication.py`: `AccessTokenAuthentication`, które przy każdym żądaniu czyta użytkownika z bazy, i `AuthenticatedRequest`, typ żądania w chronionym widoku.
- `users/serializers.py`: rejestracja, logowanie, odpowiedź z użytkownikiem i odpowiedź z tokenem, każda z jawną listą pól.
- `users/views.py`, `users/urls.py`, `users/apps.py`: `RegisterView`, `LoginView`, `CurrentUserView`.

Krok 6. Health. `health/services.py` ma `is_database_up` i `is_schema_ready` (D-17), `health/views.py` trzy widoki z `2-specyfikacja.md` rozdz. 10.2-10.4, `health/urls.py` ich adresy, a `health/apps.py` rejestrację aplikacji.

Krok 7. Testy w kontenerze.

- `Dockerfile`: etapy `base`, `test`, `source` i `runtime`, użytkownik `app`, start według D-5 i P-12.
- `docker-compose.yml`: te same usługi co w kroku 8, do pracy nad packiem. Hasło bazy bierze z `../database/.env`.
- `tests/settings.py`: zmyślone wartości środowiska i import ustawień aplikacji. Z tego pliku korzysta też `mypy`, więc `make typecheck` działa bez `.env`.
- `tests/conftest.py`: klient API, użytkownik, token i przechwycony log.

Pliki z testami, względem `tests/`:

- `unit/test_environment.py`: `CHANGE_ME` osobno dla obu sekretów, zła liczba, zła lista i nieznany klucz, bez wartości w komunikacie.
- `unit/test_serializers.py`: granice długości z obu stron, typy, spacje, brak `username`, te same wartości co w `tests/unit/test_schemas.py` packa FastAPI.
- `unit/test_tokens.py`: pola tokena, wygaśnięcie, inny klucz, inny algorytm, brak pola.
- `unit/test_logging.py`: ślad bez `DETAIL`, także gdy wartość ma nową linię, z komunikatem głównym i przyczyną.
- `integration/test_auth_api.py`: każda odpowiedź z rozdz. 10.5-10.7, wyłączone konto, `is_active` w rejestracji, email inną wielkością liter, hasło ze spacjami, dwie rejestracje na raz, jeden hash dla nieznanego emaila.
- `integration/test_errors_api.py`: nieznana ścieżka, zła metoda z tokenem i bez, body inne niż JSON, 500 bez treści wyjątku i z nagłówkiem CORS, obcy adres bez nagłówka.
- `integration/test_health_api.py`: baza działa, brak migracji, baza niedostępna (P-10).
- `integration/test_log_content.py`: log po rejestracji, logowaniu i błędzie zapisu innym niż zajęty email.
- `integration/test_migrations.py`: pusta baza, brak różnic z modelami, cofnięcie do zera i ponowne wykonanie, unikalność emaila i nazwy.

Wyjście etapu: `make full-check COMPOSE="docker compose"` zielone w katalogu części.

### Etap 2. Projekt, część `database` i README

Krok 8. `contributions/docker-compose.yml`. Porty są wystawione na `127.0.0.1` i pochodzą z głównego `.env`.

| Usługa          | Co robi                                                                                                  |
| --------------- | -------------------------------------------------------------------------------------------------------- |
| `database`      | `postgres:18.7-trixie`, wolumen `database-data` w `/var/lib/postgresql`, logi z D-18, healthcheck z D-22 |
| `migrate`       | `manage.py migrate`, po healthchecku bazy                                                                |
| `backend`       | etap `runtime`, po zakończeniu `migrate`, `dns_opt` i healthcheck z D-21                                 |
| `database-test` | profil `test`, dane w pamięci, bez portu na hoście                                                       |
| `backend-test`  | profil `test`, etap `test`, po healthchecku `database-test`                                              |

Krok 9. `template/database/`: `.env.example` z `POSTGRES_PASSWORD=CHANGE_ME`, `.gitignore` i `README.md`. README opisuje obraz, wolumen, port, połączenie przez `psql` w kontenerze i ponowną generację pod tą samą nazwą (P-11), z ostrzeżeniem, że `docker compose down -v` kasuje dane.

Krok 10. README backendu i wkład do README projektu.

- `README.md` backendu ma układ packa FastAPI z dodanymi Zasadami kodu: Co to jest, Stack, Uruchomienie z plikami env, szybkim sprawdzeniem przez `curl` i danymi, Struktura, Rozszerzanie na przykładzie `notes`, Zasady kodu, Konfiguracja, Testy i komendy developerskie. Opisuje też, że zmiana pliku env wymaga `docker compose up -d` (F-9). Nie opisuje pracy po sklonowaniu projektu, tak jak README packa Nuxta. Zasady kodu każą wskazywać użytkownika w modelach przez `settings.AUTH_USER_MODEL`.
- `contributions/README.md` zaczyna się od `## Backend - Django` i ma drugą sekcję o bazie: technologia, struktura katalogów, rozszerzanie i komendy developerskie.

Krok 11. Test rozszerzalności. Kopia części w katalogu tymczasowym i zasób `notes`: model z właścicielem, migracja, endpoint tworzenia i listy oraz testy, wszystko według samego README. Wyjście: `git diff --no-index --stat` z oryginałem i zielone `make full-check COMPOSE="docker compose"`. Zmiana w innym pliku niż wymieniony w README oznacza poprawkę w podziale kodu albo w README.

### Etap 3. Wygenerowane projekty

Krok 12. `django-pack-porty`, porty 3100, 18000 i 15432.

1. `python main.py <plik>`, potem `docker compose up -d --build` i stan usług.
2. `make test` w obu częściach, `make test-integration` i `make happy-path` dwa razy. Liczba kont przed testami backendu i po nich.
3. Lista plików obu części i szukanie `{{` w plikach `.example`.
4. Adresy portów, użytkownik procesu backendu i start z `CHANGE_ME`, osobno dla klucza i hasła.
5. Pozostałe komendy z trzech README.

Krok 13. Przeglądarka i awaria na tym samym projekcie. Wynik każdego wiersza trafia do `REVIEW.md`.

| Przejście                              | Oczekiwany wynik                                      |
| -------------------------------------- | ----------------------------------------------------- |
| rejestracja, logowanie i dane konta    | te same ekrany co z FastAPI                           |
| wylogowanie                            | powrót na logowanie                                   |
| zajęty email                           | komunikat z formularza, a w logu bazy brak adresu     |
| złe hasło                              | komunikat o złych danych                              |
| konto wyłączone w bazie po zalogowaniu | koniec sesji z komunikatem o nieaktywnym koncie       |
| zatrzymana baza                        | błąd serwera na stronie, `/health` 200, pozostałe 503 |
| powrót bazy                            | ponowna próba działa bez restartu backendu            |

Krok 14. Trwałość i ponowna generacja. Konto istnieje po `docker compose down` i `up -d --build`. Potem `docker compose down`, generacja z `--force` pod tą samą nazwą, błąd opisany w README i naprawa opisaną tam komendą.

Krok 15. `django-pack-domyslny`, konfiguracja bez sekcji `ports`: generacja, start i `docker compose down`.

Krok 16. Regresja: testy generatora i projekt `django-pack-regresja` z packami Nuxta i FastAPI.

### Zamknięcie

Krok 17. `thesis-dod-review` w sesji, potem `thesis-dod-reviewer` w trzech częściach: kod aplikacji, testy, kontener z dokumentacją. Wyniki i poprawki trafiają do `REVIEW.md`.

Krok 18. Sprzątanie: `docker compose --profile test down -v --rmi local` w trzech projektach, w packu i w kopii z kroku 11.

## Kolejność wdrożenia

1. Kroki 1-7. Przejście dalej, gdy `make full-check` jest zielone.
2. Kroki 8-11.
3. Kroki 12-16.
4. Kroki 17 i 18, `PROMPTS.md` i zamknięcie.

Przystanków nie ma. Agent zatrzymuje się tylko wtedy, gdy plan ma brak albo potrzebna jest zmiana poza packiem.

Kroki dla mnie:

- mieć włączony Docker Desktop i wolne porty 3000, 3100, 5432, 8000, 15432 i 18000,
- przejrzeć całość i zrobić commit,
- usunąć katalogi trzech projektów z `C:\wju\MyProjects`.

## Definition of Done

- K-1. `make install`, a potem `make full-check COMPOSE="docker compose"` w katalogu części kończy się kodem 0.
- K-2. Generator przechodzi krok z `contracts/`, a `git status --short contracts` niczego nie wypisuje. `test_tokens.py` i `test_auth_api.py` mają wygasły token i wyłączone konto.
- K-3. `test_errors_api.py`, `test_serializers.py` i testy hasła ze spacjami w `test_auth_api.py` zielone. Przyporządkowanie sytuacji z W-2 do W-4 do testów jest w `REVIEW.md`.
- K-4. Test dwóch rejestracji w `test_auth_api.py` zielony, a po wstawieniu sprawdzenia przed zapisem zamiast obsługi błędu bazy czerwony.
- K-5. Dwa ostatnie wiersze tabeli z kroku 13.
- K-6. `docker compose run --rm --no-deps -e DJANGO_SECRET_KEY=CHANGE_ME backend python manage.py check` i to samo z `POSTGRES_PASSWORD` kończy się kodem 1. Komunikat nazywa zmienną, a `CHANGE_ME` w nim nie ma.
- K-7. `test_log_content.py` zielony, a bez formattera czerwony. `docker compose logs database` po rejestracji zajętego emaila nie zawiera tego adresu.
- K-8. `test_migrations.py` zielony.
- K-9. Krok 14, z treścią błędu i użytą komendą w `REVIEW.md`.
- K-10. Krok 12, punkty 1 i 2. `docker compose ps -a` pokazuje `frontend`, `backend` i `database` jako healthy, a `migrate` jako `Exited (0)`. Liczba kont przed testami backendu i po nich jest ta sama. Po `docker compose down` lista usług jest pusta.
- K-11. Krok 15, wszystkie komendy z kodem 0.
- K-12. Tabela z kroku 13 z wynikiem każdego wiersza w `REVIEW.md`.
- K-13. `docker compose port` dla `frontend`, `backend` i `database` podaje adres `127.0.0.1`, a `docker compose exec backend id -un` daje `app`.
- K-14. Lista plików `backend/` i `database/` w projekcie równa się liście z packa bez `docker-compose.yml`, powiększonej o `.env` obu części i `.env.local` backendu. W `.env.local.example` nie ma `{{`.
- K-15. Krok 11. Zmienione istniejące pliki to tylko `config/settings.py` i `api/urls.py`.
- K-16. Lista komend z trzech README z wynikiem każdej w `REVIEW.md`. README projektu ma punkty z KA-OUT-03 i komendy z KA-TEST-05. Pierwsza komenda przechodzi, a druga niczego nie wypisuje:

```text
npx --no-install prettier --check --ignore-path .gitignore "template_packs/backend_django_postgres/**/*.md"
```

```text
git grep -nIP --untracked "[\x{2010}-\x{2027}\x{2190}-\x{21FF}\x{2212}\x{2215}\x{00D7}\x{00B7}\x{02BC}\x{037E}\x{0400}-\x{04FF}\x{2600}-\x{27BF}\x{1F300}-\x{1FAFF}]" -- template_packs/backend_django_postgres plans/django_template_pack
```

- K-17. Krok 16 z kodem 0, a `git status --short` różni się od stanu z kroku 1 tylko plikami packa i inicjatywy.
- K-18. `REVIEW.md` ma wyniki z kroku 17, bez otwartych blokerów.

## Ryzyka

- Django 6.1.5 ma wyjść 2027-01-05. Gdy implementacja się przeciągnie, manifest i `pyproject.toml` podniosę razem, bo wersja stoi w obu.
- `django-cors-headers` nie ma wydania od września 2025. Gdy przestanie działać z nowszym Django, zastąpi je własne middleware, a testy CORS zostaną.
- Czas odpowiedzi przy zatrzymanej bazie zależy od DNS-u Dockera na danym komputerze. `dns_opt` go ogranicza, ale pomiar jest tylko z jednego Windowsa.
- Przerwanie `make test` w trakcie, np. przez Ctrl+C, może zostawić `database-test`. Następne `make test` ją sprząta.
- `make run` nie wstaje bez działającej bazy, bo `runserver` sprawdza przy starcie migracje. README każe najpierw uruchomić usługę `database`.
- `pip-audit` sprawdza też `pip` ze środowiska, więc stary `pip` daje czerwony wynik bez błędu w packu. README podaje jego aktualizację.
- `docker compose config` bez nazwy usługi wypisuje sekrety. Agent podaje zawsze usługę bez sekretów, np. `backend-test`.
- Plik compose do pracy nad packiem agent sprawdza tylko przez usługi testowe, bo nie może utworzyć plików `.env`. Te same usługi sprawdza w wygenerowanym projekcie.

## Otwarte pytania

Brak.

## Pliki uzupełniające

Brak.
