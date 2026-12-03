import pytest
from pydantic import ValidationError

from app.core.config import AuthSettings, DatabaseSettings, Environment, Settings


@pytest.mark.parametrize("key_length", [32, 64])
def test_auth_settings_accepts_long_enough_key(key_length: int) -> None:
    """Sprawdza, że AuthSettings przyjmuje klucz o długości co najmniej 32 znaków."""
    secret_key = "x" * key_length
    auth_settings = AuthSettings(secret_key=secret_key)
    assert auth_settings.secret_key.get_secret_value() == secret_key


@pytest.mark.parametrize("key_length", [0, 31])
def test_auth_settings_rejects_too_short_key(key_length: int) -> None:
    """Sprawdza, że AuthSettings odrzuca klucz krótszy niż 32 znaki."""
    secret_key = "x" * key_length
    with pytest.raises(ValidationError):
        AuthSettings(secret_key=secret_key)


@pytest.mark.parametrize(("algorithm", "min_length"), [("HS256", 32), ("HS384", 48), ("HS512", 64)])
def test_auth_settings_requires_key_length_matching_algorithm(algorithm: str, min_length: int) -> None:
    """Sprawdza, że minimalna długość klucza zależy od algorytmu HMAC, zgodnie z RFC 7518."""
    assert AuthSettings(algorithm=algorithm, secret_key="x" * min_length).algorithm == algorithm
    with pytest.raises(ValidationError):
        AuthSettings(algorithm=algorithm, secret_key="x" * (min_length - 1))


@pytest.mark.parametrize("algorithm", ["none", "RS256", "hs256"])
def test_auth_settings_rejects_unsupported_algorithm(algorithm: str) -> None:
    """Sprawdza, że AUTH__ALGORITHM przyjmuje tylko HS256, HS384 i HS512."""
    with pytest.raises(ValidationError):
        AuthSettings(algorithm=algorithm, secret_key="x" * 64)


@pytest.mark.parametrize("lifetime", [0, -5])
def test_auth_settings_rejects_non_positive_token_lifetime(lifetime: int) -> None:
    """Sprawdza, że czas życia tokena musi być większy od 0."""
    with pytest.raises(ValidationError):
        AuthSettings(token_lifetime_min=lifetime, secret_key="x" * 32)


def test_settings_forbid_database_echo_in_production() -> None:
    """Sprawdza, że na produkcji nie da się włączyć wypisywania zapytań SQL do logów."""
    with pytest.raises(ValidationError):
        Settings(environment=Environment.PRODUCTION, database=DatabaseSettings(echo=True), auth=AuthSettings(secret_key="x" * 32))


def test_settings_allow_database_echo_locally() -> None:
    """Sprawdza, że lokalnie wypisywanie zapytań SQL jest dozwolone."""
    settings = Settings(environment=Environment.LOCAL, database=DatabaseSettings(echo=True), auth=AuthSettings(secret_key="x" * 32))
    assert settings.database.echo
