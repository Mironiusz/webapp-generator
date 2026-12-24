"""Wspólne dane i fixtury testów."""

import io
import logging
from collections.abc import Iterator

import pytest
from django.db import connection
from pytest_django.plugin import DjangoDbBlocker
from rest_framework.test import APIClient

from users.models import User
from users.services import register_user
from users.tokens import create_access_token

EMAIL = "janina.testowa@example.com"
PASSWORD = "Haslo-testowe-123"
USERNAME = "janina-testowa"
EMAIL_WITH_254_CHARACTERS = "a" * 64 + "@" + ".".join(["b" * 63, "c" * 63, "d" * 57]) + ".com"

REGISTRATION = {"email": EMAIL, "password": PASSWORD, "username": USERNAME}
CREDENTIALS = {"email": EMAIL, "password": PASSWORD}

REGISTER_PATH = "/api/v1/auth/register"
LOGIN_PATH = "/api/v1/auth/login"
ME_PATH = "/api/v1/auth/me"

CLOSED_PORT = 1


@pytest.fixture
def api_client() -> APIClient:
    """Daje klienta API bez tokena."""
    return APIClient()


@pytest.fixture
def user(db: None) -> User:
    """Daje użytkownika zapisanego w bazie."""
    return register_user(email=EMAIL, password=PASSWORD, username=USERNAME)


@pytest.fixture
def access_token(user: User) -> str:
    """Daje ważny token użytkownika z fixtury user."""
    return create_access_token(user)


@pytest.fixture
def captured_log() -> Iterator[io.StringIO]:
    """Przechwytuje log od poziomu DEBUG w tej postaci, w jakiej aplikacja wypisuje go na standardowe wyjście."""
    assert logging.getLogger().isEnabledFor(logging.DEBUG)
    console = logging.getHandlerByName("console")
    assert isinstance(console, logging.StreamHandler)
    log = io.StringIO()
    stdout = console.setStream(log)
    yield log
    console.setStream(stdout)


@pytest.fixture
def unreachable_database(django_db_setup: None, django_db_blocker: DjangoDbBlocker, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Kieruje połączenia z bazą na port, na którym nic nie słucha."""
    with django_db_blocker.unblock():
        connection.close()
        monkeypatch.setitem(connection.settings_dict, "PORT", CLOSED_PORT)
        yield
        connection.close()
