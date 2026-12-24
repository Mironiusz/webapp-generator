# PostgreSQL Database

## Co to jest

Ta część to baza danych projektu. Nie ma własnego kodu: działa na oficjalnym obrazie `postgres:18.7-trixie`, a tabele tworzą migracje backendu. Usługę `database` opisuje `docker-compose.yml` w roocie projektu.

## Uruchomienie

Bazę uruchamia Docker Compose z roota projektu, razem z pozostałymi częściami. Komendy z tego README wywołuje się w roocie projektu.

Inne usługi łączą się z bazą pod adresem `database:5432`. Na hoście baza jest dostępna tylko z tego komputera, pod `127.0.0.1` i portem `DATABASE_PORT` z głównego `.env`. Nazwa bazy i użytkownik to `app`, a hasło jest w `database/.env`.

### Szybkie sprawdzenie

Klient `psql` jest w kontenerze i nie pyta o hasło:

```bash
docker compose exec database psql -U app -d app
```

`\dt` wypisuje tabele, a `\q` kończy pracę. Konta użytkowników są w tabeli `users_user`.

## Struktura

```text
database/
|-- .env            hasło bazy
|-- .env.example    wzór pliku .env
```

## Rozszerzanie

Tabele zmienia się tylko migracjami backendu, co opisuje [backend/README.md](../backend/README.md).

Ustawienia serwera PostgreSQL są w `docker-compose.yml`, w `command` usługi `database`. Każde to dwa kolejne elementy listy, np. limit połączeń:

```yaml
- -c
- max_connections=200
```

Zmiana działa po `docker compose up -d`.

## Konfiguracja

| Zmienna             | Plik   | Domyślnie      | Opis                                                            |
| ------------------- | ------ | -------------- | --------------------------------------------------------------- |
| `POSTGRES_PASSWORD` | `.env` | brak, wymagana | hasło użytkownika `app`, co najmniej 32 znaki, jak w backendzie |

To samo hasło jest w `backend/.env`. Obraz ustawia je tylko przy pierwszym starcie z pustym wolumenem, więc sama zmiana w plikach nie zmienia hasła w bazie.

W logu bazy nie ma treści zapytań ani wartości pól z błędów, bo mogą zawierać dane użytkowników. Ustawiają to `log_error_verbosity` i `log_min_error_statement` w `docker-compose.yml`.

## Komendy developerskie

| Komenda                                           | Co robi                                   |
| ------------------------------------------------- | ----------------------------------------- |
| `docker compose up -d database`                   | uruchamia samą bazę                       |
| `docker compose exec database psql -U app -d app` | otwiera klienta bazy, bez pytania o hasło |
| `docker compose logs database`                    | pokazuje log bazy                         |

## Dane

Dane leżą w wolumenie `database-data`. Przeżyją `docker compose down` i `docker compose up -d --build`.

`docker compose down -v` kasuje wolumen razem ze wszystkimi danymi i nie da się tego cofnąć.

### Ponowne wygenerowanie projektu i zmiana hasła

Projekt wygenerowany jeszcze raz pod tą samą nazwą dostaje nowe hasło, jeśli nie było go w konfiguracji, a wolumen ze starym hasłem zostaje. Usługa `migrate` kończy się wtedy błędem, a backend nie wstaje. W `docker compose logs migrate` jest `password authentication failed for user "app"`. Tak samo jest po ręcznej zmianie hasła w obu plikach `.env`.

Żeby zachować dane, ustaw w bazie hasło z `.env`. Uruchom bazę i otwórz `psql`:

```bash
docker compose up -d database
docker compose exec database psql -U app -d app
```

W `psql` wykonaj:

```text
\getenv new_password POSTGRES_PASSWORD
ALTER USER app PASSWORD :'new_password';
\q
```

Potem uruchom projekt przez `docker compose up -d`.

Jeśli dane nie są potrzebne, wystarczy `docker compose down -v` i `docker compose up -d --build`.
