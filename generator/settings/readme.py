README_INTRO = """# Aplikacja webowa

Projekt składa się z frontendu i backend-db stacka, czyli backendu razem z bazą danych. Frontend komunikuje się z backendem wyłącznie przez HTTP API o ustalonym kontrakcie, więc każdą część można rozwijać osobno, dopóki kontrakt się nie zmienia. Na start projekt ma rejestrację, logowanie tokenem JWT i pobieranie danych zalogowanego użytkownika.

Wszystkie części działają w kontenerach Dockera, które uruchamia Docker Compose z katalogu głównego projektu.

## Wymagania

- Docker z Docker Compose v2
- make do testów i komend developerskich

Wymagane wersje narzędzi każdej części opisuje jej README.md.

## Uruchomienie

```bash
docker compose up -d --build
```

Pierwsze uruchomienie buduje obrazy, więc trwa dłużej. Frontend jest pod `http://localhost:<FRONTEND_PORT>`, a backend pod `http://localhost:<BACKEND_PORT>`, gdzie porty pochodzą z głównego `.env`.

Projekt zatrzymuje:

```bash
docker compose down
```

Ta komenda usuwa kontenery, ale zostawia wolumeny, więc dane bazy zostają. `docker compose down -v` usuwa je razem z kontenerami.

## Pliki środowiskowe

Główny `.env` zawiera porty części projektu, np. `BACKEND_PORT`, z których korzysta `docker-compose.yml`. Każda część ma własne pliki:

- `.env` z sekretami części, podanymi przy generowaniu projektu albo wylosowanymi
- `.env.local` z ustawieniami lokalnymi, które nie są sekretami, np. adresami innych części, tylko w częściach, które go potrzebują

Pliki `.env.example` i `.env.local.example` są ich wzorami. `.env.example` części ma te same klucze co `.env`, ale z wartością `CHANGE_ME`.

## Struktura projektu

| Ścieżka                | Zawartość                                                      |
| ---------------------- | -------------------------------------------------------------- |
| `frontend/`            | aplikacja frontendu                                            |
| `backend/`             | aplikacja backendu                                             |
| `database/`            | usługa bazy danych, tylko w stackach z osobnym kontenerem bazy |
| `docker-compose.yml`   | usługi wszystkich części projektu                              |
| `.env`, `.env.example` | porty części projektu                                          |
| `.gitignore`           | wykluczenie plików `.env` i `.env.local` z repozytorium        |

Każda część ma własny katalog z README.md, który opisuje jej konfigurację, narzędzia i komendy. Kolejne sekcje opisują części w skrócie.
"""

README_OUTRO = """## Testy

Testy działają w kontenerach Dockera, więc nie wymagają instalowania zależności projektu na komputerze. Każdą komendę wywołuje się w katalogu podanej części.

| Komenda                 | Katalog    | Co robi                                                                       |
| ----------------------- | ---------- | ----------------------------------------------------------------------------- |
| `make test`             | `frontend` | uruchamia testy frontendu                                                     |
| `make test`             | `backend`  | uruchamia testy backendu                                                      |
| `make test-integration` | `frontend` | sprawdza, czy klient HTTP frontendu rozumie odpowiedzi backendu               |
| `make happy-path`       | `frontend` | rejestruje użytkownika, loguje go i pobiera jego dane klientem HTTP frontendu |

Testy integracyjne i happy path działają na uruchomionym projekcie, więc przed nimi uruchom `docker compose up -d --build`. Zakładają w bazie konta testowe z adresami w domenie `example.com`.
"""
