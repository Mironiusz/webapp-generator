## Backend - FastAPI + SQLite

Backend to aplikacja FastAPI z asynchronicznym SQLAlchemy 2. Baza SQLite jest plikiem w wolumenie Dockera, więc projekt nie ma osobnego kontenera bazy. Schemę bazy zmieniają migracje Alembica, które przed startem backendu wykonuje jednorazowa usługa `migrate`.

Dokumentacja API (Swagger) jest pod `http://localhost:<BACKEND_PORT>/docs`, gdzie `BACKEND_PORT` to port z głównego `.env`. Szczegóły konfiguracji i narzędzi opisuje [backend/README.md](backend/README.md).

### Struktura katalogu backend

| Ścieżka             | Zawartość                                                                              |
| ------------------- | -------------------------------------------------------------------------------------- |
| `app/main.py`       | budowa aplikacji, podpięcie routerów, CORS i handlerów błędów                          |
| `app/api/`          | wspólne zależności, obsługa błędów, endpointy health i router API `/api/v1`            |
| `app/core/`         | konfiguracja z plików env (opis w `CONFIG.md`), logger, JWT i hashowanie haseł         |
| `app/db/`           | baza modeli, mixiny, sesja bazy i rejestr modeli dla Alembica                          |
| `app/modules/`      | moduły domenowe, np. `users` z rejestracją, logowaniem i pobraniem użytkownika         |
| `app/exceptions.py` | bazowe błędy HTTP, z których dziedziczą błędy modułów                                  |
| `migrations/`       | migracje Alembica                                                                      |
| `tests/`            | testy jednostkowe w `unit/` oraz testy z bazą i API w `integration/`                   |

### Rozszerzanie

Nowa funkcjonalność to nowy moduł w `app/modules/<nazwa>/`, zbudowany tak jak `users`:

- `models.py` - modele SQLAlchemy dziedziczące z `Base` i mixinów z `app/db/mixins.py`
- `schemas.py` - schemy Pydantic requestów i response'ów
- `service.py` - logika modułu, która dostaje sesję bazy jako parametr
- `router.py` - endpointy na `APIRouter`, a ich błędy w OpenAPI opisuje `error_responses`
- `exceptions.py` - błędy modułu dziedziczące z klas w `app/exceptions.py`
- `deps.py` - zależności FastAPI modułu, np. `CurrentUserDep` z `users` daje zalogowanego użytkownika

Potem:

1. Dopnij router modułu w `app/api/v1/router.py`.
2. Dodaj modele do `app/db/registry.py`, żeby Alembic je widział.
3. W katalogu `backend`, w środowisku wirtualnym z `backend/README.md`, uruchom `make migrate`, a potem `python -m alembic revision --autogenerate -m "<opis>"`. Sprawdź wygenerowaną migrację w `migrations/versions/`.

Nowa migracja wykona się w Dockerze przy kolejnym `docker compose up -d --build`.

### Komendy developerskie

| Komenda                          | Co robi                                                                     |
| -------------------------------- | --------------------------------------------------------------------------- |
| `docker compose logs -f backend` | śledzi log backendu                                                         |
| `docker compose logs migrate`    | pokazuje log migracji, gdy backend nie wstaje                               |
| `docker compose ps -a`           | pokazuje stan usług, poprawnie `migrate` w `Exited (0)` i `backend` healthy |
| `make check`                     | w katalogu `backend` uruchamia lint, typecheck i sprawdzenie zależności     |
| `make test`                      | w katalogu `backend` uruchamia testy w kontenerze `backend-test`            |
| `make full-check`                | w katalogu `backend` uruchamia wszystkie sprawdzenia razem z testami        |
| `make format`                    | w katalogu `backend` formatuje kod ruffem                                   |

Usługa `backend-test` w `docker-compose.yml` służy tylko do testów i ma profil `test`, więc `docker compose up` jej nie uruchamia. Pełny spis komend `make` jest w `backend/README.md`.
