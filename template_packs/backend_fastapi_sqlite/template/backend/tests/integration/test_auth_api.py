import sqlite3
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient
from httpx2 import Response

from app.core.config import ApiSettings, Settings, get_settings
from app.core.security import create_access_token, decode_access_token
from app.main import create_app

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
ME_URL = "/api/v1/auth/me"

EMAIL = "jan@example.com"
PASSWORD = "Haslo-testowe-123"


def _register(client: TestClient, **fields: Any) -> Response:
    """Rejestruje użytkownika poprawnymi danymi testowymi, które można nadpisać albo uzupełnić."""
    return client.post(REGISTER_URL, json={"email": EMAIL, "password": PASSWORD, **fields})


def _login(client: TestClient, email: str = EMAIL, password: str = PASSWORD) -> Response:
    """Loguje użytkownika podanym emailem i hasłem."""
    return client.post(LOGIN_URL, json={"email": email, "password": password})


def _register_and_login(client: TestClient) -> str:
    """Rejestruje użytkownika testowego, loguje go i zwraca jego token."""
    assert _register(client).status_code == 201
    token: str = _login(client).json()["access_token"]
    return token


def _bearer(token: str) -> dict[str, str]:
    """Buduje nagłówek Authorization z tokenem typu bearer."""
    return {"Authorization": f"Bearer {token}"}


def _signed_token(sub: str, key: str, lifetime: timedelta) -> str:
    """Podpisuje token z podanym `sub`, kluczem i czasem życia liczonym od teraz."""
    issued_at = datetime.now(UTC)
    return jwt.encode({"sub": sub, "iat": issued_at, "exp": issued_at + lifetime}, key, algorithm=get_settings().auth.algorithm)


def _set_active(database_path: Path, email: str, is_active: bool) -> None:
    """Zmienia flagę is_active użytkownika bezpośrednio w bazie, z pominięciem API."""
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute("UPDATE users SET is_active = ? WHERE email = ?", (is_active, email))


def _assert_error(response: Response, status_code: int, detail: str) -> None:
    """KA-API-14: sprawdza status i to, że body błędu ma tylko pole detail, a 401 ma nagłówek WWW-Authenticate."""
    assert response.status_code == status_code
    assert response.json() == {"detail": detail}
    if status_code == 401:
        assert response.headers["www-authenticate"] == "Bearer"


def test_register_returns_created_user(client: TestClient) -> None:
    """KA-API-07: rejestracja odpowiada 201 i obiektem użytkownika z kontraktu."""
    response = _register(client, username="jan")
    assert response.status_code == 201
    assert response.json() == {"id": 1, "username": "jan", "email": EMAIL, "is_active": True}


def test_register_without_username_returns_null_username(client: TestClient) -> None:
    """KA-API-07: bez username pole username w odpowiedzi ma wartość null."""
    response = _register(client)
    assert response.status_code == 201
    assert response.json()["username"] is None


def test_register_ignores_fields_outside_contract(client: TestClient) -> None:
    """KA-API-07: pola spoza kontraktu, np. is_active, są ignorowane."""
    response = _register(client, is_active=False, id=99)
    assert response.status_code == 201
    assert response.json() == {"id": 1, "username": None, "email": EMAIL, "is_active": True}


def test_register_stores_email_lowercase(client: TestClient) -> None:
    """Spec 10.1: email jest zapisywany małymi literami."""
    response = _register(client, email="Jan@Example.COM")
    assert response.status_code == 201
    assert response.json()["email"] == EMAIL


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"password": PASSWORD}, id="brak email"),
        pytest.param({"email": EMAIL}, id="brak hasla"),
        pytest.param({"email": "bez-malpy", "password": PASSWORD}, id="zly email"),
        pytest.param({"email": EMAIL, "password": "x" * 7}, id="haslo 7 znakow"),
        pytest.param({"email": EMAIL, "password": "x" * 129}, id="haslo 129 znakow"),
        pytest.param({"email": EMAIL, "password": PASSWORD, "username": "ab"}, id="username 2 znaki"),
        pytest.param({"email": EMAIL, "password": PASSWORD, "username": "u" * 65}, id="username 65 znakow"),
        pytest.param({"email": EMAIL, "password": 12345678}, id="zly typ hasla"),
    ],
)
def test_register_rejects_invalid_data(client: TestClient, body: dict[str, Any]) -> None:
    """KA-API-08: każde naruszenie reguł walidacji daje 400 Invalid request data."""
    _assert_error(client.post(REGISTER_URL, json=body), 400, "Invalid request data")


def test_register_rejects_malformed_json(client: TestClient) -> None:
    """Spec 10.1: body, które nie jest poprawnym JSON-em, daje 400 Invalid request data."""
    response = client.post(REGISTER_URL, content=b"{zly json", headers={"Content-Type": "application/json"})
    _assert_error(response, 400, "Invalid request data")


@pytest.mark.parametrize(
    "fields",
    [
        pytest.param({"username": "inny"}, id="ten sam email"),
        pytest.param({"email": "JAN@EXAMPLE.COM", "username": "inny"}, id="email innymi literami"),
        pytest.param({"email": "inny@example.com", "username": "jan"}, id="ten sam username"),
    ],
)
def test_register_rejects_existing_user(client: TestClient, fields: dict[str, str]) -> None:
    """KA-API-09: istniejący email, także innymi literami, albo istniejący username dają 409 User already exists."""
    assert _register(client, username="jan").status_code == 201
    _assert_error(_register(client, **fields), 409, "User already exists")


def test_login_returns_bearer_token_for_user(client: TestClient) -> None:
    """KA-API-02: logowanie odpowiada 200, tokenem typu bearer i tokenem wskazującym zalogowanego użytkownika."""
    user_id = _register(client).json()["id"]

    response = _login(client)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"access_token", "token_type"}
    assert body["token_type"] == "bearer"
    assert decode_access_token(body["access_token"]) == str(user_id)


def test_login_accepts_email_in_any_case(client: TestClient) -> None:
    """Spec 10.1: email jest porównywany małymi literami, więc logowanie działa niezależnie od wielkości liter."""
    _register(client)
    assert _login(client, email="JAN@Example.com").status_code == 200


@pytest.mark.parametrize(("email", "password"), [(EMAIL, "Zle-haslo-123"), ("nikt@example.com", PASSWORD)], ids=["zle haslo", "brak konta"])
def test_login_rejects_invalid_credentials(client: TestClient, email: str, password: str) -> None:
    """KA-API-03: złe hasło i nieistniejący email dają tę samą odpowiedź 401 Invalid credentials."""
    _register(client)
    _assert_error(_login(client, email=email, password=password), 401, "Invalid credentials")


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"email": EMAIL}, id="brak hasla"),
        pytest.param({"password": PASSWORD}, id="brak email"),
        pytest.param({"email": "bez-malpy", "password": PASSWORD}, id="zly email"),
    ],
)
def test_login_rejects_invalid_data(client: TestClient, body: dict[str, str]) -> None:
    """KA-API-03: brakujące pole albo niepoprawny email dają 400 Invalid request data."""
    _assert_error(client.post(LOGIN_URL, json=body), 400, "Invalid request data")


def test_login_rejects_inactive_user_without_token(client: TestClient, database_path: Path) -> None:
    """KA-API-12: nieaktywny użytkownik z poprawnym hasłem dostaje 403 Inactive user i nie dostaje tokena."""
    _register(client)
    _set_active(database_path, EMAIL, is_active=False)
    _assert_error(_login(client), 403, "Inactive user")


def test_me_returns_current_user(client: TestClient) -> None:
    """KA-API-05: /me z poprawnym tokenem odpowiada 200 i danymi zalogowanego użytkownika."""
    token = _register_and_login(client)

    response = client.get(ME_URL, headers=_bearer(token))
    assert response.status_code == 200
    assert response.json() == {"id": 1, "username": None, "email": EMAIL, "is_active": True}


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param({}, id="brak naglowka"),
        pytest.param({"Authorization": "Bearer to-nie-jest-token"}, id="niepoprawny token"),
        pytest.param({"Authorization": "Basic amFuOmhhc2xv"}, id="inny schemat"),
    ],
)
def test_me_rejects_missing_or_malformed_token(client: TestClient, headers: dict[str, str]) -> None:
    """KA-API-04: brak nagłówka, niepoprawny token albo inny schemat niż Bearer dają 401 Not authenticated."""
    _register_and_login(client)
    _assert_error(client.get(ME_URL, headers=headers), 401, "Not authenticated")


def test_me_rejects_expired_token(client: TestClient) -> None:
    """KA-API-04: wygasły token istniejącego użytkownika daje 401 Not authenticated."""
    _register_and_login(client)
    token = _signed_token("1", get_settings().auth.secret_key.get_secret_value(), timedelta(seconds=-1))
    _assert_error(client.get(ME_URL, headers=_bearer(token)), 401, "Not authenticated")


def test_me_rejects_token_signed_with_other_key(client: TestClient) -> None:
    """KA-API-04: token istniejącego użytkownika podpisany innym kluczem daje 401 Not authenticated."""
    _register_and_login(client)
    token = _signed_token("1", "inny-klucz-" + "x" * 64, timedelta(minutes=5))
    _assert_error(client.get(ME_URL, headers=_bearer(token)), 401, "Not authenticated")


@pytest.mark.parametrize("subject", ["999", "nie-liczba"])
def test_me_rejects_token_of_unknown_user(client: TestClient, subject: str) -> None:
    """KA-API-04: poprawnie podpisany token wskazujący nieistniejącego użytkownika daje 401 Not authenticated."""
    _register_and_login(client)
    _assert_error(client.get(ME_URL, headers=_bearer(create_access_token(subject))), 401, "Not authenticated")


def test_me_rejects_user_deactivated_after_login(client: TestClient, database_path: Path) -> None:
    """KA-API-13: token użytkownika dezaktywowanego po jego wydaniu daje 403 Inactive user."""
    token = _register_and_login(client)
    _set_active(database_path, EMAIL, is_active=False)
    _assert_error(client.get(ME_URL, headers=_bearer(token)), 403, "Inactive user")


async def _raise_unexpected_error() -> None:
    """Endpoint testowy, który symuluje nieobsłużony błąd serwera."""
    raise RuntimeError("szczegol, ktory nie moze wyciec do klienta")


def test_unhandled_error_returns_contract_500(settings: Settings) -> None:
    """Spec 10.1: nieobsłużony błąd daje 500 Internal server error w formacie JSON, bez szczegółów wyjątku."""
    application = create_app(settings)
    application.add_api_route("/test/unexpected-error", _raise_unexpected_error)

    with TestClient(application, raise_server_exceptions=False) as client:
        response = client.get("/test/unexpected-error")

    _assert_error(response, 500, "Internal server error")


class TestCors:
    """Spec 9.2: backend odpowiada nagłówkami CORS tylko originom z API__CORS_ORIGINS."""

    ALLOWED_ORIGIN = "http://localhost:3000"

    @pytest.fixture
    def settings(self, settings: Settings) -> Settings:
        """Podmienia ustawienia API na listę originów, metod i nagłówków taką jak w .env.local.example."""
        api = ApiSettings(cors_origins=[self.ALLOWED_ORIGIN], allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])
        return settings.model_copy(update={"api": api})

    def test_preflight_from_allowed_origin_is_accepted(self, client: TestClient) -> None:
        """Sprawdza, że preflight z dozwolonego originu przechodzi i odsyła ten origin."""
        response = client.options(
            REGISTER_URL,
            headers={"Origin": self.ALLOWED_ORIGIN, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "Content-Type"},
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == self.ALLOWED_ORIGIN

    def test_request_from_other_origin_gets_no_cors_header(self, client: TestClient) -> None:
        """Sprawdza, że odpowiedź dla obcego originu nie ma nagłówka zezwalającego przeglądarce na jej odczyt."""
        response = client.get("/health", headers={"Origin": "http://evil.example.com"})
        assert response.status_code == 200
        assert "access-control-allow-origin" not in response.headers
