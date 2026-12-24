## Backend - Django

Backend to aplikacja Django 6.1 z Django REST Framework, uruchamiana przez Gunicorna. Schemę bazy zmieniają migracje Django, które przed startem backendu wykonuje jednorazowa usługa `migrate`.

API jest pod `http://localhost:<BACKEND_PORT>/api/v1/`, a stan aplikacji pod `http://localhost:<BACKEND_PORT>/health/ready`, gdzie `BACKEND_PORT` to port z głównego `.env`. Konfigurację, zasady kodu i narzędzia opisuje [backend/README.md](backend/README.md).

### Struktura katalogu backend

| Ścieżka     | Zawartość                                                                                 |
| ----------- | ----------------------------------------------------------------------------------------- |
| `manage.py` | komendy Django, np. `migrate` i `makemigrations`                                          |
| `config/`   | zmienne środowiskowe, ustawienia Django, format logu i główna lista adresów               |
| `api/`      | adresy aplikacji pod `/api/v1/`, bazowa klasa i obsługa błędów, wspólne pola serializerów |
| `users/`    | rejestracja, logowanie, token i dane zalogowanego użytkownika                             |
| `health/`   | endpointy `/health`, `/health/db` i `/health/ready`                                       |
| `tests/`    | testy bez bazy w `unit/` oraz testy z bazą i API w `integration/`                         |

### Rozszerzanie backendu

Nowa funkcjonalność to nowa aplikacja Django obok `manage.py`, zbudowana tak jak `users`:

- pusty `__init__.py` i `apps.py` - rejestracja aplikacji
- `models.py` - modele, które wskazują użytkownika przez `settings.AUTH_USER_MODEL`
- `services.py` - logika bez wiedzy o HTTP
- `serializers.py` - dane z requestu i odpowiedzi
- `exceptions.py` - błędy dziedziczące z `ApplicationError`
- `views.py` i `urls.py` - endpointy, które domyślnie wymagają logowania

Potem:

1. Dopisz aplikację do `INSTALLED_APPS` w `config/settings.py`.
2. Dodaj jej adresy w `api/urls.py`.
3. W katalogu `backend`, w środowisku wirtualnym z `backend/README.md` i przy działającym projekcie, uruchom `python manage.py makemigrations <aplikacja>`, a potem `make format`.

Nowa migracja wykona się w Dockerze przy kolejnym `docker compose up -d --build`. Cały przykład z kodem i testami jest w `backend/README.md`.

### Komendy developerskie backendu

| Komenda                          | Co robi                                                                                 |
| -------------------------------- | --------------------------------------------------------------------------------------- |
| `docker compose logs -f backend` | śledzi log backendu                                                                     |
| `docker compose logs migrate`    | pokazuje log migracji, gdy backend nie wstaje                                           |
| `docker compose ps -a`           | pokazuje stan usług, poprawnie `migrate` w `Exited (0)`, `database` i `backend` healthy |
| `make check`                     | w katalogu `backend` uruchamia lint, typecheck i sprawdzenie zależności                 |
| `make test`                      | w katalogu `backend` uruchamia testy w kontenerze `backend-test`                        |
| `make full-check`                | w katalogu `backend` uruchamia wszystkie sprawdzenia razem z testami                    |
| `make format`                    | w katalogu `backend` formatuje kod ruffem                                               |

`make test` potrzebuje tylko Dockera i make, a pozostałe komendy `make` także środowiska wirtualnego. Usługi `backend-test` i `database-test` mają profil `test`, więc `docker compose up` ich nie uruchamia. Pełny spis komend jest w `backend/README.md`.

## Baza danych - PostgreSQL

Baza to PostgreSQL 18 w oficjalnym obrazie, jako usługa `database`. Z tego komputera jest dostępna pod `127.0.0.1:<DATABASE_PORT>`, z bazą i użytkownikiem `app`. Zapisuje dane w wolumenie `database-data`.

Projekt wygenerowany ponownie pod tą samą nazwą może mieć inne hasło niż stary wolumen i wtedy `migrate` kończy się błędem. Naprawę bez utraty danych opisuje [database/README.md](database/README.md).

### Struktura katalogu database

| Ścieżka                | Zawartość                             |
| ---------------------- | ------------------------------------- |
| `.env`, `.env.example` | hasło bazy i jego wzór                |
| `README.md`            | połączenie z bazą, dane, zmiana hasła |

### Rozszerzanie bazy

Tabele zmienia się tylko migracjami backendu. Ustawienia serwera PostgreSQL dopisuje się w `docker-compose.yml`, a przykład jest w [database/README.md](database/README.md).

### Komendy developerskie bazy

| Komenda                                           | Co robi                                   |
| ------------------------------------------------- | ----------------------------------------- |
| `docker compose exec database psql -U app -d app` | otwiera klienta bazy, bez pytania o hasło |
| `docker compose logs database`                    | pokazuje log bazy                         |
| `docker compose down -v`                          | zatrzymuje projekt i kasuje dane bazy     |
