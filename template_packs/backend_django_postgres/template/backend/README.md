# Django Backend

## Co to jest

Ten backend to baza, z której można rozwinąć dowolną aplikację. Zawiera podstawowe endpointy i logikę użytkownika, których potrzebuje prawie każda większa aplikacja.

Zapewnia:

- rejestrację i logowanie za pomocą emaila
- weryfikację hasła zapisanego jako hash
- token JWT i dane zalogowanego użytkownika
- oznaczenie użytkownika jako aktywnego lub nieaktywnego
- stan aplikacji, bazy i migracji pod `/health`, `/health/db` i `/health/ready`

## Stack

- Django 6.1 i Django REST Framework, uruchamiane przez Gunicorna
- PostgreSQL 18 przez psycopg 3
- pydantic-settings do zmiennych środowiskowych
- PyJWT (HS256) do tokenów, wbudowany w Django PBKDF2 do hashowania haseł
- django-cors-headers do CORS
- pytest z pytest-django i pytest-cov, ruff, mypy strict
- vulture, deptry, bandit i pip-audit do martwego kodu, zależności i bezpieczeństwa

## Uruchomienie

Backend uruchamia Docker Compose z roota projektu, razem z pozostałymi częściami. Wymaga Docker Engine 25 lub nowszego i Docker Compose v2. Komendy `docker compose` z tego README wywołuje się w roocie projektu.

Compose czeka, aż baza zacznie przyjmować połączenia, wykonuje jednorazową usługę `migrate`, a dopiero potem uruchamia backend. Jeśli migracja się nie powiedzie, backend nie wstanie, a przyczyna jest w `docker compose logs migrate`. Poprawny stan w `docker compose ps -a` to `migrate` w stanie `Exited (0)`, a `database` i `backend` w stanie `Up (healthy)`.

Port hosta backendu to `BACKEND_PORT` z głównego `.env`. W kontenerze backend zawsze słucha na porcie `8000`.

### Pliki env

Generator utworzył w katalogu `backend` dwa pliki:

- `.env` z sekretami `DJANGO_SECRET_KEY` i `POSTGRES_PASSWORD`, podanymi w konfiguracji albo wylosowanymi
- `.env.local` z ustawieniami lokalnymi

Backend sprawdza je przy starcie. Zła wartość i sekret krótszy niż 32 znaki kończą start błędem, który podaje nazwę zmiennej, bez jej wartości. Nieznaną nazwę zgłaszają tylko komendy uruchomione na hoście, np. `make run`. Kontener ją pomija, więc po literówce działa z wartością domyślną.

Kontener dostaje zawartość tych plików, gdy powstaje. Po zmianie uruchom `docker compose up -d`, bo `docker compose restart` zostawia stare wartości.

### Szybkie sprawdzenie

Komendy działają w Git Bash, na Linuksie i na macOS. Zamiast `8000` podaj swój `BACKEND_PORT`:

```bash
curl http://localhost:8000/health/ready
```

```bash
curl http://localhost:8000/api/v1/auth/register -H "Content-Type: application/json" -d '{"email": "ala@example.com", "password": "haslo-ali-123"}'
```

```bash
curl http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d '{"email": "ala@example.com", "password": "haslo-ali-123"}'
```

```bash
curl http://localhost:8000/api/v1/auth/me -H "Authorization: Bearer <access_token z logowania>"
```

Pierwsza odpowiedź ma `schema_status` równy `ready`, a ostatnia dane założonego konta.

### Dane

Dane są w bazie PostgreSQL, w wolumenie `database-data`. Przeżyją `docker compose down` i `docker compose up -d --build`, a usunie je `docker compose down -v`. Połączenie z bazą, zmianę hasła i ponowne wygenerowanie projektu opisuje [database/README.md](../database/README.md).

## Struktura

```text
backend/
|-- manage.py             komendy Django
|-- config/
|   |-- environment.py    zmienne środowiskowe, czytane tylko tutaj
|   |-- settings.py       ustawienia Django i lista aplikacji
|   |-- logging.py        format logu bez danych z błędów bazy
|   |-- urls.py           adresy health, API i handlery błędów Django
|   |-- wsgi.py           wejście dla Gunicorna
|-- api/
|   |-- urls.py           adresy aplikacji pod /api/v1/
|   |-- exceptions.py     ApplicationError, bazowa klasa błędów aplikacji
|   |-- error_handlers.py zamiana każdego błędu na {"detail": ...}
|   |-- fields.py         pola, które nie zmieniają wartości z requestu
|   |-- parsers.py        czytanie body w formacie JSON
|-- users/                konto użytkownika: rejestracja, logowanie, token i migracje
|-- health/               endpointy /health, /health/db i /health/ready
|-- tests/
|   |-- settings.py       ustawienia testów i mypy
|   |-- conftest.py       wspólne dane i fixtury
|   |-- assertions.py     sprawdzenie odpowiedzi z błędem
|   |-- unit/             testy bez bazy: środowisko, serializery, tokeny, log
|   |-- integration/      testy z bazą PostgreSQL: endpointy, migracje, treść logu
```

## Rozszerzanie

Nowa funkcjonalność to nowa aplikacja Django obok `manage.py`, zbudowana tak jak `users`. Z istniejących plików zmieniają się tylko dwa: `config/settings.py` i `api/urls.py`. Przykład dodaje notatki zalogowanego użytkownika.

1. Utwórz katalog `notes` z pustym `__init__.py` i plikiem `apps.py`:

```python
from django.apps import AppConfig


class NotesConfig(AppConfig):
    """Aplikacja z notatkami użytkownika."""

    name = "notes"
```

2. `notes/models.py` - model, który wskazuje użytkownika przez `settings.AUTH_USER_MODEL`:

```python
from django.conf import settings
from django.db import models


class Note(models.Model):
    """Notatka, którą widzi tylko jej właściciel."""

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)

    def __str__(self) -> str:
        """Zwraca numer notatki, bo tytuł nie powinien trafić do logu."""
        return f"Note {self.pk}"
```

3. `notes/services.py` - logika bez wiedzy o HTTP:

```python
from django.db.models import QuerySet

from notes.models import Note
from users.models import User


def create_note(owner: User, title: str) -> Note:
    """Zapisuje notatkę użytkownika."""
    return Note.objects.create(owner=owner, title=title)


def list_notes(owner: User) -> QuerySet[Note]:
    """Zwraca notatki użytkownika od najstarszej."""
    return Note.objects.filter(owner=owner).order_by("id")
```

4. `notes/serializers.py` - osobno dane z requestu i odpowiedź:

```python
from rest_framework import serializers

from api.fields import StrictCharField
from notes.models import Note


class NoteCreateSerializer(serializers.Serializer[Note]):
    """Dane nowej notatki."""

    title = StrictCharField(max_length=200)


class NoteSerializer(serializers.ModelSerializer[Note]):
    """Notatka w odpowiedzi API."""

    class Meta:
        """Jawna lista pól odpowiedzi."""

        model = Note
        fields = ("id", "title")
```

5. `notes/views.py` - widok, który bez dodatkowych ustawień wymaga logowania:

```python
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from notes.serializers import NoteCreateSerializer, NoteSerializer
from notes.services import create_note, list_notes
from users.authentication import AuthenticatedRequest


class NotesView(APIView):
    """Notatki zalogowanego użytkownika."""

    def get(self, request: AuthenticatedRequest) -> Response:
        """Zwraca listę notatek."""
        return Response(NoteSerializer(list_notes(request.user), many=True).data)

    def post(self, request: AuthenticatedRequest) -> Response:
        """Tworzy notatkę i zwraca jej dane."""
        serializer = NoteCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        note = create_note(owner=request.user, **serializer.validated_data)
        return Response(NoteSerializer(note).data, status=status.HTTP_201_CREATED)
```

6. `notes/urls.py` - adresy aplikacji:

```python
"""Adresy notatek."""

from django.urls import path

from notes.views import NotesView

urlpatterns = [
    path("", NotesView.as_view()),
]
```

7. W `config/settings.py` dopisz `"notes"` do `INSTALLED_APPS`, a w `api/urls.py` dodaj `path("notes", include("notes.urls"))`. Ścieżki z kontraktu nie kończą się ukośnikiem.
8. W katalogu `backend`, w środowisku wirtualnym z sekcji Narzędzia jakości i przy działającym projekcie, utwórz migrację i sformatuj ją:

```bash
python manage.py makemigrations notes
make format
```

9. Dopisz testy w `tests/integration/test_notes_api.py`, korzystając z fixtur z `tests/conftest.py`:

```python
import pytest
from rest_framework.test import APIClient

from notes.services import create_note
from tests.assertions import assert_error
from users.services import register_user

NOTES_PATH = "/api/v1/notes"


@pytest.fixture
def notes_client(api_client: APIClient, access_token: str) -> APIClient:
    """Daje klienta API z tokenem użytkownika."""
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
    return api_client


def test_user_sees_created_note(notes_client: APIClient) -> None:
    """Utworzona notatka jest na liście właściciela."""
    created = notes_client.post(NOTES_PATH, {"title": "Zakupy"}, format="json")
    assert created.status_code == 201
    assert notes_client.get(NOTES_PATH).json() == [created.json()]


def test_user_does_not_see_other_notes(notes_client: APIClient) -> None:
    """Lista nie zawiera notatek innego użytkownika."""
    create_note(owner=register_user(email="inny@example.com", password="haslo-innego-123", username=None), title="Cudza")
    assert notes_client.get(NOTES_PATH).json() == []


def test_notes_require_login(api_client: APIClient) -> None:
    """Bez tokena lista jest niedostępna."""
    assert_error(api_client.get(NOTES_PATH), 401, "Not authenticated")
```

10. Uruchom `make full-check`, a potem `docker compose up -d --build` w roocie projektu. Nowa migracja wykona się przy tym starcie.

Błędy nowej aplikacji dziedziczą z `ApplicationError`, tak jak w `users/exceptions.py`. Wystarczy je rzucić, a odpowiedź z ich kodem i treścią powstaje sama. Zmiana istniejącego modelu wymaga nowej migracji, a wykonanej migracji się nie edytuje.

## Zasady kodu

### Gdzie zapadają decyzje

Każda decyzja stoi w jednym pliku, a reszta kodu go woła.

| Decyzja                                              | Plik                         |
| ---------------------------------------------------- | ---------------------------- |
| nazwa, typ i wartość domyślna zmiennej środowiskowej | `config/environment.py`      |
| kod i treść odpowiedzi z błędem                      | `api/error_handlers.py`      |
| kod i treść błędu konkretnej aplikacji               | `<aplikacja>/exceptions.py`  |
| kto wysłał request                                   | `users/authentication.py`    |
| zawartość i sprawdzenie tokena                       | `users/tokens.py`            |
| czy konto może korzystać z API                       | `users/services.py`          |
| zapis adresu email małymi literami                   | `users/models.py`            |
| reguły pól requestu i pola odpowiedzi                | `<aplikacja>/serializers.py` |

### Warstwy

- Widok sprawdza request serializerem, woła funkcję z `services.py` i zwraca odpowiedź. Nie łapie błędów i nie woła ORM.
- Funkcja z `services.py` nie zna requestu ani odpowiedzi. Przyjmuje i zwraca zwykłe wartości i modele, a problem zgłasza wyjątkiem.
- Aplikacja może importować z `api/` i z innej aplikacji. `api/` importuje aplikacje tylko w `api/urls.py`. Plik `api/exceptions.py` nie importuje widoków DRF, bo Django nie wstałoby przez import w kółko.

### Dane

- Model wskazuje użytkownika przez `settings.AUTH_USER_MODEL`, a nie przez klasę `User`.
- Unikalności pilnuje baza. Kod łapie `IntegrityError` poza blokiem `transaction.atomic()`, tak jak `register_user`, bo sprawdzenie przed zapisem przepuszcza dwa requesty na raz.
- Kilka zapisów w jednej operacji stoi w jednym `transaction.atomic()`, bo Django domyślnie zatwierdza każdy zapis osobno.

### Bezpieczeństwo i błędy

- Widok domyślnie wymaga logowania. Publiczny ma `authentication_classes = ()` i `permission_classes = (AllowAny,)`, tak jak `LoginView`.
- Każdy błąd ma body `{"detail": "..."}` ze stałym tekstem po angielsku. Treść wyjątku trafia tylko do logu.
- Pola requestu to `StrictCharField` i `StrictEmailField`. Zwykły `CharField` obcina spacje i zamienia liczbę na tekst, więc hasło ze spacją na końcu przestałoby działać.
- Request z body musi mieć nagłówek `Content-Length`, który przeglądarka i `curl` dodają same. Body wysłane w kawałkach Django widzi jako puste i odpowiada 400.
- Serializer odpowiedzi ma jawną listę pól, żeby nowa kolumna nie wyszła sama na zewnątrz.
- W logu nie ma haseł, tokenów, adresów email ani body requestu. Błąd bazy traci w logu wszystko poza pierwszą linią, bo PostgreSQL dopisuje dalej wartości pól.
- `DEBUG` jest zawsze wyłączony, bo strona błędu Django pokazuje konfigurację i łamie format błędów. Ślad wyjątku jest w `docker compose logs backend`.

### Styl

- Funkcje, klasy i metody mają docstringi po polsku, a nazwy w kodzie są po angielsku. Komentarzy w treści funkcji nie ma.
- Funkcja ma złożoność cyklomatyczną najwyżej 10, a linia najwyżej 200 znaków. Komentarzy, które wyłączają narzędzie, nie ma. Fałszywy alarm trafia do `pyproject.toml`.

### Co ma mieć test

- Nowy endpoint: poprawna odpowiedź, każdy błąd, brak tokena i dane innego użytkownika, w `tests/integration/`.
- Nowa reguła pola: wartość po obu stronach granicy, w `tests/unit/`.
- Odpowiedź z błędem sprawdza `assert_error`, razem z całym body i nagłówkiem `WWW-Authenticate`.

## Konfiguracja

Zmienne środowiskowe czyta tylko `config/environment.py`, a reszta kodu bierze wartości z `django.conf.settings`. Zmienna procesu wygrywa z `.env.local`, a `.env.local` z `.env`.

| Zmienna                         | Plik         | Domyślnie                               | Opis                                                    |
| ------------------------------- | ------------ | --------------------------------------- | ------------------------------------------------------- |
| `DJANGO_SECRET_KEY`             | `.env`       | brak, wymagana                          | klucz podpisu tokenów JWT, co najmniej 32 znaki         |
| `POSTGRES_PASSWORD`             | `.env`       | brak, wymagana                          | hasło bazy, takie samo jak w `database/.env`            |
| `POSTGRES_HOST`                 | `.env.local` | `127.0.0.1`                             | adres bazy przy pracy bez Dockera                       |
| `POSTGRES_PORT`                 | `.env.local` | `5432`                                  | port bazy przy pracy bez Dockera, równy `DATABASE_PORT` |
| `CORS_ALLOWED_ORIGINS`          | `.env.local` | `[]`                                    | adresy, z których przeglądarka może wołać API           |
| `ACCESS_TOKEN_LIFETIME_MINUTES` | `.env.local` | `60`                                    | czas życia tokena w minutach, większy od 0              |
| `DJANGO_ALLOWED_HOSTS`          | `.env.local` | `["localhost", "127.0.0.1", "backend"]` | hosty, pod którymi backend odpowiada                    |
| `DJANGO_LOG_LEVEL`              | `.env.local` | `INFO`                                  | `DEBUG`, `INFO`, `WARNING`, `ERROR` albo `CRITICAL`     |

- Generator nie wpisał do `.env.local` dwóch ostatnich zmiennych. Dopisz je, gdy potrzebujesz innej wartości.
- `DJANGO_ALLOWED_HOSTS` zastępuje całą listę domyślną. Zostaw w niej `127.0.0.1`, z którego korzysta healthcheck, i `backend`, z którego korzystają testy frontendu.
- Listy podaje się jako JSON, np. `CORS_ALLOWED_ORIGINS='["http://localhost:3000"]'`.
- W kontenerze adres i port bazy ustawia `docker-compose.yml`, więc `POSTGRES_HOST` i `POSTGRES_PORT` z pliku nie mają na nie wpływu.
- Nazwa bazy i użytkownik to stałe `app`, wpisane w `config/settings.py` i w `docker-compose.yml`.
- Po zmianie `FRONTEND_PORT` w głównym `.env` zmień też port w `CORS_ALLOWED_ORIGINS`, a po zmianie `DATABASE_PORT` port w `POSTGRES_PORT`. Po zmianie `BACKEND_PORT` zmień adres API w konfiguracji frontendu.
- Po zmianie `DJANGO_SECRET_KEY` wydane tokeny przestają działać i trzeba zalogować się ponownie.

## Testy i komendy developerskie

### Docker

Komendy wywołuje się w roocie projektu.

| Komenda                          | Co robi                                              |
| -------------------------------- | ---------------------------------------------------- |
| `docker compose up -d --build`   | buduje obrazy, wykonuje migracje i uruchamia projekt |
| `docker compose ps -a`           | pokazuje stan usług, także zakończonej `migrate`     |
| `docker compose logs -f backend` | śledzi log backendu                                  |
| `docker compose logs migrate`    | pokazuje log migracji, gdy backend nie wstaje        |
| `docker compose down`            | zatrzymuje i usuwa kontenery, baza zostaje           |
| `docker compose down -v`         | zatrzymuje kontenery i usuwa wolumeny, w tym bazę    |

### Testy

Testy działają w kontenerze, więc na hoście wystarczą Docker i make. W katalogu `backend` uruchom:

```bash
make test
```

`make test` buduje etap `test` z `Dockerfile` jako usługę `backend-test`, uruchamia dla niej osobną bazę `database-test` i wykonuje pytest. Obie usługi mają profil `test`, więc `docker compose up` ich nie uruchamia. `database-test` ma dane w pamięci i własne hasło, więc testy nie dotykają bazy projektu, a po testach znika. Po przerwaniu testów przez Ctrl+C może zostać, a usunie ją następne `make test`. `make coverage` robi to samo z raportem pokrycia kodu.

Kontener testowy nie dostaje `.env` ani `.env.local`. Konfigurację testów ustawia `tests/settings.py`, zanim wczyta `config/settings.py`.

Najważniejsze fixtury z `tests/conftest.py`:

| Fixtura                | Co daje                                           |
| ---------------------- | ------------------------------------------------- |
| `api_client`           | klient API bez tokena                             |
| `user`                 | użytkownik zapisany w bazie                       |
| `access_token`         | ważny token tego użytkownika                      |
| `captured_log`         | log w tej postaci, w jakiej wypisuje go aplikacja |
| `unreachable_database` | połączenie z portem, na którym nie ma bazy        |

Test, który sięga do bazy bez fixtury `user` albo `access_token`, potrzebuje znacznika `pytest.mark.django_db`. Bez niego pytest-django przerywa go błędem.

### Narzędzia jakości

Lint, typecheck i pozostałe narzędzia uruchamia się lokalnie na hoście, w katalogu `backend`. Potrzebujesz Pythona 3.13 i make. Utwórz środowisko wirtualne poleceniem `python -m venv venv` i aktywuj je:

- Git Bash: `source venv/Scripts/activate`
- PowerShell: `venv\Scripts\Activate.ps1`
- Linux i macOS: `source venv/bin/activate`

Następnie:

```bash
python -m pip install --upgrade pip
make install
make check
```

Pierwsza komenda jest potrzebna, bo `make audit` sprawdza też sam `pip`, a wersja z nowego środowiska może mieć znane podatności.

`make check` to szybkie sprawdzenie bez testów. Wszystkie sprawdzenia razem z testami w kontenerze uruchamia `make full-check`.

Spis komend `make`:

| Komenda            | Co robi                                                                 |
| ------------------ | ----------------------------------------------------------------------- |
| `make install`     | instaluje projekt w trybie edytowalnym z zależnościami deweloperskimi   |
| `make lint`        | uruchamia wszystkie linty, obecnie `lint-python`                        |
| `make lint-python` | sprawdza kod i formatowanie ruffem                                      |
| `make format`      | formatuje kod i poprawia to, co ruff umie poprawić sam                  |
| `make typecheck`   | uruchamia mypy                                                          |
| `make test`        | uruchamia pytest w kontenerze `backend-test`                            |
| `make coverage`    | uruchamia w kontenerze pytest z raportem pokrycia kodu                  |
| `make deadcode`    | szuka martwego kodu vulture                                             |
| `make deps`        | sprawdza deptry, czy zależności w `pyproject.toml` zgadzają się z kodem |
| `make security`    | szuka banditem niebezpiecznych konstrukcji w kodzie                     |
| `make audit`       | sprawdza pip-audit, czy zainstalowane paczki mają znane podatności      |
| `make check`       | lint, typecheck i deps                                                  |
| `make full-check`  | lint, typecheck, deps, deadcode, security, audit i testy                |
| `make migrate`     | wykonuje migracje na bazie z `.env.local`                               |
| `make run`         | uruchamia backend na hoście z przeładowaniem na `127.0.0.1:8000`        |

Konfiguracja narzędzi jest w `pyproject.toml`. Nazwy, które czyta tylko Django albo DRF, np. opcje `Meta` modelu, vulture uzna za martwy kod. Takie nazwy dopisuje się do `ignore_names` w `[tool.vulture]`, a zależności potrzebne bez importu do `[tool.deptry.per_rule_ignores]`. Katalog `.vscode/` poleca rozszerzenia VS Code i formatuje pliki przy zapisie.

### Uruchomienie bez Dockera

`make run` uruchamia backend na hoście, a baza zostaje w Dockerze. Port `8000` musi być wolny, więc najpierw zatrzymaj kontener backendu:

```bash
docker compose up -d database
docker compose stop backend
```

Potem w katalogu `backend`, w środowisku wirtualnym:

```bash
make migrate
make run
```

Frontend szuka backendu pod `BACKEND_PORT`, więc współpracuje z `make run` tylko wtedy, gdy ten port to `8000`.
