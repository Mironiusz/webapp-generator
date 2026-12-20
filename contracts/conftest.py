from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import httpx2
import pytest

from contracts.helpers import LOGIN_PATH, REGISTER_PATH, create_field_value


def pytest_addoption(parser: pytest.Parser) -> None:
    """
    Dodaje wymaganą opcję --backend-url z adresem działającego backendu, np. http://127.0.0.1:8000.
    Opcja nie ma wartości domyślnej, żeby testy nie trafiły przypadkiem w inny backend.
    """
    parser.addoption("--backend-url", action="store", required=True, help="Add staging backend url")


@pytest.fixture(scope="session")
def client(request: pytest.FixtureRequest) -> Iterator[httpx2.Client]:
    """
    Zwraca klienta HTTP, który wysyła requesty pod adres z opcji --backend-url, i zamyka go po ostatnim teście.
    Klient jest wspólny dla wszystkich testów, więc token podaje się w nagłówku requestu, a nie w kliencie.
    """
    backend_url = request.config.getoption("--backend-url")
    with httpx2.Client(base_url=backend_url) as http_client:
        yield http_client


@pytest.fixture
def credentials() -> dict[str, str]:
    """
    Zwraca poprawny email i hasło użytkownika, który jeszcze nie istnieje.
    Email jest losowy i zapisany małymi literami, bo baza jest wspólna dla wszystkich testów i kroku 10.
    """
    return {
        "email": create_field_value(64, "email"),
        "password": create_field_value(64),
    }


@pytest.fixture
def username() -> str:
    """Zwraca losowy username o dozwolonej długości, z tego samego powodu co losowy email."""
    return create_field_value(32)


@pytest.fixture
def registered_user(client: httpx2.Client, credentials: dict[str, str], username: str) -> dict[str, Any]:
    """
    Rejestruje użytkownika z credentials i username i zwraca obiekt użytkownika z odpowiedzi.
    Sprawdza status 201, żeby nieudana rejestracja nie wyglądała jak błąd endpointu, którego dotyczy test.
    """
    response = client.post(REGISTER_PATH, json={**credentials, "username": username})
    assert response.status_code == 201
    user: dict[str, Any] = response.json()
    return user


@pytest.fixture
def access_token(client: httpx2.Client, credentials: dict[str, str], registered_user: dict[str, Any]) -> str:
    """
    Loguje zarejestrowanego użytkownika i zwraca jego token.
    Sprawdza status 200 z tego samego powodu co registered_user.
    """
    response = client.post(LOGIN_PATH, json={"email": registered_user["email"], "password": credentials["password"]})
    assert response.status_code == 200
    token: str = response.json()["access_token"]
    return token
