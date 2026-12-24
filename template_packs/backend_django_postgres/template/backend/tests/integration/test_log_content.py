import io

import pytest
from django.db import connection
from django.db.models import CheckConstraint, Q
from rest_framework.test import APIClient

from tests.conftest import CREDENTIALS, EMAIL, LOGIN_PATH, ME_PATH, PASSWORD, REGISTER_PATH, REGISTRATION, USERNAME
from users.models import User


def _find_user_data(log: str) -> list[str]:
    """Zwraca dane z rejestracji, które są w logu, razem z początkiem każdego hasha hasła."""
    return [value for value in (EMAIL, PASSWORD, USERNAME, "pbkdf2_sha256$") if value in log]


@pytest.mark.django_db
def test_log_has_no_user_data(api_client: APIClient, captured_log: io.StringIO) -> None:
    """Udane i odrzucone żądania nie zostawiają w logu hasła, hasha, tokena, emaila ani nazwy użytkownika."""
    assert api_client.post(REGISTER_PATH, REGISTRATION, format="json").status_code == 201
    assert api_client.post(REGISTER_PATH, REGISTRATION, format="json").status_code == 409
    assert api_client.post(REGISTER_PATH, {**REGISTRATION, "password": PASSWORD * 10}, format="json").status_code == 400
    assert api_client.post(LOGIN_PATH, {**CREDENTIALS, "password": f"{PASSWORD}-zle"}, format="json").status_code == 401
    token = api_client.post(LOGIN_PATH, CREDENTIALS, format="json").json()["access_token"]
    assert api_client.get(ME_PATH, headers={"Authorization": f"Bearer {token}"}).status_code == 200
    assert api_client.get(ME_PATH, headers={"Authorization": f"Bearer {token}x"}).status_code == 401

    log = captured_log.getvalue()
    assert "odrzucony przez walidację, pola: password" in log
    assert _find_user_data(log) == []
    assert token not in log


@pytest.mark.django_db
def test_failed_save_is_logged_without_row_values(captured_log: io.StringIO) -> None:
    """Błąd zapisu inny niż zajęty email daje 500, a w logu jest jego ślad z przyczyną, ale bez wartości wiersza."""
    with connection.schema_editor() as schema_editor:
        schema_editor.add_constraint(User, CheckConstraint(condition=Q(is_active=False), name="only_inactive_users"))

    response = APIClient(raise_request_exception=False).post(REGISTER_PATH, REGISTRATION, format="json")
    assert response.status_code == 500

    log = captured_log.getvalue()
    assert "Traceback" in log
    assert "psycopg.errors.CheckViolation" in log
    assert "only_inactive_users" in log
    assert _find_user_data(log) == []


@pytest.mark.usefixtures("unreachable_database")
def test_unreachable_database_is_logged_with_reason(api_client: APIClient, captured_log: io.StringIO) -> None:
    """Wpis o niedostępnej bazie podaje powód, a nie sam fakt."""
    api_client.get("/health/db")
    log = captured_log.getvalue()
    assert "Baza danych nie odpowiada: connection" in log
    assert "Connection refused" in log
