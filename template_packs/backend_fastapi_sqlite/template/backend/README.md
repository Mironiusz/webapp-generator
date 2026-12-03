# FastAPI Backend

## Co to jest

Ten backend to baza, z której można rozwinąć dowolną aplikację. Zawiera podstawowe endpointy i logikę użytkownika, których potrzebuje prawie każda większa aplikacja.

Zapewnia:

- jednoznaczną identyfikację użytkownika
- logowanie za pomocą emaila
- rejestrację za pomocą emaila
- weryfikację hasła zapisanego jako hash
- oznaczenie użytkownika jako aktywnego lub nieaktywnego

## Stack

- FastAPI i Uvicorn
- SQLAlchemy 2 async, SQLite przez aiosqlite
- Alembic do migracji
- Pydantic i pydantic-settings do walidacji i konfiguracji
- PyJWT (HS256) do tokenów, pwdlib z Argon2 do hashowania
- pytest z pytest-cov, ruff, mypy strict
- vulture, deptry, bandit i pip-audit do martwego kodu, zależności i bezpieczeństwa

## Uruchomienie

Backend uruchamia Docker Compose z roota projektu, razem z pozostałymi częściami. Wymaga Docker Engine 25 lub nowszego i Docker Compose v2. Komendy `docker compose` z tego README wywołuje się w roocie projektu.

Compose ustawia w kontenerze ścieżki bazy i logów, a przed startem backendu wykonuje jednorazową usługę `migrate`. Jeśli migracja się nie powiedzie, backend nie wstanie, a log znajdziesz w `docker compose logs migrate`. Poprawny stan w `docker compose ps -a` to `migrate` w stanie `Exited (0)` i `backend` w stanie `Up (healthy)`.

Port hosta backendu to `BACKEND_PORT` z głównego `.env`. W kontenerze backend zawsze słucha na porcie `8000`.

### Pliki env

Generator utworzył w katalogu `backend` plik `.env` z `AUTH__SECRET_KEY` podanym w konfiguracji albo wylosowanym i `.env.local` z ustawieniami lokalnymi. Oba pliki są w `.gitignore`, więc po sklonowaniu repozytorium trzeba je utworzyć z przykładów:

```bash
cp .env.example .env
cp .env.local.example .env.local
```

W `.env` ustaw wtedy swój `AUTH__SECRET_KEY`. Klucz musi mieć co najmniej 32 znaki dla domyślnego algorytmu `HS256`, 48 dla `HS384` i 64 dla `HS512`. Nie zostawiaj wartości z `.env.example`, bo jest w repozytorium. Nowy klucz wygenerujesz poleceniem:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Szybkie sprawdzenie

Najwygodniej sprawdzić backend Swaggerem pod `http://localhost:<BACKEND_PORT>/docs`:

1. `GET /health/ready` zwraca 200 i `schema_status` jest `ready`.
2. Wywołaj `POST /api/v1/auth/register`, a potem `POST /api/v1/auth/login` z tym samym emailem i hasłem.
3. Skopiuj z response `access_token`, kliknij Authorize i wklej sam token, bez przedrostka `Bearer`.
4. `GET /api/v1/auth/me` zwraca zarejestrowanego użytkownika.

### Dane

Baza leży w wolumenie `backend-data` i przeżyje `docker compose down` oraz `docker compose up -d --build`. Usunie ją dopiero `docker compose down -v`.

## Struktura

```text
backend/
|-- app/
|   |-- main.py           budowa aplikacji: routery, CORS i handlery błędów
|   |-- exceptions.py     bazowe błędy HTTP: 400, 401, 403, 404 i 409
|   |-- api/
|   |   |-- deps.py       wspólne zależności, np. SessionDep z sesją bazy
|   |   |-- errors.py     format błędów i error_responses do OpenAPI
|   |   |-- system/       endpointy /health, /health/db i /health/ready
|   |   |-- v1/router.py  router /api/v1, do którego dopina się routery modułów
|   |-- core/             config.py (opis w CONFIG.md), logger.py i security.py z JWT i hashowaniem
|   |-- db/               base.py, mixins.py, session.py i registry.py z modelami dla Alembica
|   |-- modules/users/    rejestracja, logowanie i GET /api/v1/auth/me
|-- migrations/           env.py Alembica i migracje w versions/RRRR/MM/
|-- tests/
|   |-- conftest.py       konfiguracja testów i fixtury, np. client i db_session
|   |-- unit/             testy jednostkowe: konfiguracja, bezpieczeństwo, schemy, logger
|   |-- integration/      testy z prawdziwą bazą: migracje, service users i endpointy API
```

## Rozszerzanie

Nowa funkcjonalność to nowy moduł w `app/modules/<nazwa>/`, zbudowany tak jak `users`. Przykład dla modułu `notes`:

1. `models.py` - model dziedziczący z mixinów i `Base`, np. `class Note(IdMixin, CreatedAtMixin, Base)` z `__tablename__ = "notes"` i polami `Mapped[...] = mapped_column(...)`.
2. `schemas.py` - osobne schemy Pydantic dla requestu i response'u, np. `NoteCreate` i `NoteRead` z `model_config = ConfigDict(from_attributes=True)`.
3. `exceptions.py` - błędy dziedziczące z klas w `app/exceptions.py`, każdy z własnym `detail`.
4. `service.py` - asynchroniczne funkcje, które dostają `AsyncSession` jako pierwszy parametr i rzucają błędy modułu.
5. `router.py` - `notes_router = APIRouter(prefix="/notes")` z endpointami, które dostają `SessionDep`, a chronione także `CurrentUserDep` z `app.modules.users.deps`. Możliwe błędy endpointu opisuje `responses=error_responses(...)`.
6. W `app/api/v1/router.py` dopnij `v1_router.include_router(notes_router)`.
7. W `app/db/registry.py` zaimportuj model i dopisz go do `__all__`, żeby Alembic go widział.
8. W katalogu `backend`, w środowisku wirtualnym, uruchom `make migrate`, a potem `python -m alembic revision --autogenerate -m "notes table"`. Sprawdź wygenerowany plik w `migrations/versions/`.
9. Dopisz testy jednostkowe w `tests/unit/`, a testy z bazą i API w `tests/integration/`, korzystając z fixtur z `tests/conftest.py`. Potem uruchom `make full-check`.

Błędy dziedziczące z `AppError` handler z `app/api/errors.py` zamienia na odpowiedź `{"detail": ...}` z ich kodem HTTP, więc w kodzie modułu wystarczy je rzucić. Nowa migracja wykona się w Dockerze przy kolejnym `docker compose up -d --build`.

## Konfiguracja

Konfigurację wczytuje `app/core/config.py`. W kontenerze trafia do niej zawartość plików `.env` i `.env.local` przekazana przez compose.

- `.env` przechowuje sekrety, a `.env.local` pozostałe ustawienia potencjalnie różne dla różnych maszyn. Oba pliki są w `.gitignore`.
- Pola zagnieżdżone rozdziela `__`, np. `AUTH__SECRET_KEY` trafia do `settings.auth.secret_key`.
- Listy podaje się jako JSON, np. `API__CORS_ORIGINS='["http://localhost:3000"]'`.
- Ścieżki bazy i logu w kontenerze ustawia `docker-compose.yml` w roocie projektu. Wartości `DATABASE__URL` i `LOG__FILE_PATH` z plików env nie mają na nie wpływu.

Najważniejsze zmienne:

| Zmienna                    | Domyślnie      | Opis                                                    |
| -------------------------- | -------------- | ------------------------------------------------------- |
| `AUTH__SECRET_KEY`         | brak, wymagana | klucz podpisu tokenów JWT, długość zależna od algorytmu |
| `AUTH__ALGORITHM`          | `HS256`        | algorytm podpisu tokenów: `HS256`, `HS384` albo `HS512` |
| `AUTH__TOKEN_LIFETIME_MIN` | `60`           | czas życia tokena w minutach, większy od 0              |
| `ENVIRONMENT`              | `local`        | `local` albo `production`                               |
| `API__CORS_ORIGINS`        | `["*"]`        | originy, z których przeglądarka może wołać API          |
| `DATABASE__ECHO`           | `false`        | czy wypisywać zapytania SQL do logów                    |

## Testy i komendy developerskie

### Docker

Komendy wywołuje się w roocie projektu.

| Komenda                          | Co robi                                                 |
| -------------------------------- | ------------------------------------------------------- |
| `docker compose up -d --build`   | buduje obrazy, wykonuje migracje i uruchamia projekt    |
| `docker compose ps -a`           | pokazuje stan usług, także zakończonej `migrate`        |
| `docker compose logs -f backend` | śledzi log backendu                                     |
| `docker compose logs migrate`    | pokazuje log migracji, gdy backend nie wstaje           |
| `docker compose down`            | zatrzymuje i usuwa kontenery, baza zostaje              |
| `docker compose down -v`         | zatrzymuje kontenery i usuwa wolumeny, w tym bazę       |

### Testy

Testy działają w kontenerze, więc na hoście wystarczą Docker i make. W katalogu `backend` uruchom:

```bash
make test
```

`make test` buduje etap `test` z `Dockerfile` jako usługę `backend-test` z `docker-compose.yml` w roocie projektu i uruchamia w niej pytest. Kontener znika po testach, a obraz zostaje, więc kolejne uruchomienia korzystają z cache. `make coverage` robi to samo z raportem pokrycia kodu. Usługa `backend-test` ma profil `test`, więc `docker compose up` jej nie uruchamia.

Obraz testowy nie zawiera `.env` ani `.env.local`, a compose ich do niego nie przekazuje. Konfigurację testów, np. `AUTH__SECRET_KEY`, ustawia `tests/conftest.py`, zanim cokolwiek zaimportuje `app`. Zmienne środowiskowe wygrywają z plikami env, więc testy dają ten sam wynik także na hoście.

Testy jednostkowe leżą w `tests/unit/`, a integracyjne, z prawdziwą bazą SQLite i endpointami, w `tests/integration/`. Każdy test dostaje własną bazę po migracjach, skopiowaną z bazy zmigrowanej raz na sesję. Najważniejsze fixtury z `tests/conftest.py`:

| Fixtura         | Co daje                                                                 |
| --------------- | ----------------------------------------------------------------------- |
| `client`        | `TestClient` aplikacji z bazą testu i uruchomionym lifespanem           |
| `db_session`    | `AsyncSession` do bazy testu, zbudowaną tak jak w aplikacji             |
| `database_path` | plik bazy testu, np. do zmiany danych przez `sqlite3` z pominięciem API |
| `settings`      | ustawienia z bazą testu, do zbudowania aplikacji z inną konfiguracją    |
| `migrator`      | `upgrade` i `downgrade` Alembica na wskazanym pliku bazy                |

Inną bazę dla grupy testów daje nadpisanie fixtury `database_path` w klasie testów, tak jak w `tests/integration/test_health_api.py` dla bazy bez migracji.

### Narzędzia jakości

Lint, typecheck i pozostałe narzędzia uruchamia się lokalnie na hoście, w katalogu `backend`. Potrzebujesz Pythona 3.13 i make. Utwórz środowisko wirtualne poleceniem `python -m venv venv` i aktywuj je:

- Git Bash: `source venv/Scripts/activate`
- PowerShell: `venv\Scripts\Activate.ps1`
- Linux i macOS: `source venv/bin/activate`

Następnie:

```bash
make install
make check
```

`make check` to szybkie sprawdzenie bez testów. Wszystkie sprawdzenia razem z testami w kontenerze uruchamia `make full-check`.

Spis komend `make`:

| Komenda            | Co robi                                                                  |
| ------------------ | ------------------------------------------------------------------------ |
| `make install`     | instaluje projekt w trybie edytowalnym z zależnościami deweloperskimi    |
| `make lint`        | uruchamia wszystkie linty, obecnie `lint-python`                         |
| `make lint-python` | sprawdza kod i formatowanie ruffem                                       |
| `make format`      | formatuje kod i poprawia to, co ruff umie poprawić sam                   |
| `make typecheck`   | uruchamia mypy                                                           |
| `make test`        | uruchamia pytest w kontenerze `backend-test`                             |
| `make coverage`    | uruchamia w kontenerze pytest z raportem pokrycia kodu w `app`           |
| `make deadcode`    | szuka martwego kodu vulture                                              |
| `make deps`        | sprawdza deptry, czy zależności w `pyproject.toml` zgadzają się z kodem  |
| `make security`    | skanuje banditem `app` i `migrations`                                    |
| `make audit`       | sprawdza pip-audit, czy zainstalowane paczki mają znane podatności       |
| `make check`       | lint, typecheck i deps                                                   |
| `make full-check`  | lint, typecheck, deps, deadcode, security, audit i testy                 |
| `make migrate`     | wykonuje migracje na lokalnej bazie `app.db` w katalogu `backend`        |
| `make run`         | uruchamia backend lokalnie z przeładowaniem na `127.0.0.1:8000`          |

`make run` korzysta z lokalnej bazy, więc najpierw uruchom `make migrate`. Port `8000` nie może być wtedy zajęty, np. przez backend w Dockerze z `BACKEND_PORT=8000`.

Konfiguracja narzędzi jest w `pyproject.toml`. Nazwy używane tylko przez framework, np. pola schem i modeli, których kod nie czyta wprost, vulture uzna za martwy kod. Takie nazwy dopisuje się do `ignore_names` w `[tool.vulture]`, a zależności potrzebne bez importu, np. sterownik bazy, do `[tool.deptry.per_rule_ignores]`.
