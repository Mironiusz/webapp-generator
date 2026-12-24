from pathlib import Path

import pytest
from pydantic import ValidationError
from pydantic_settings import SettingsError

from config.environment import Environment


@pytest.mark.parametrize("name", ["DJANGO_SECRET_KEY", "POSTGRES_PASSWORD"])
def test_rejects_secret_from_example_file(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    """CHANGE_ME z pliku przykładowego zatrzymuje start, a komunikat nazywa zmienną i nie pokazuje jej wartości."""
    monkeypatch.setenv(name, "CHANGE_ME")
    with pytest.raises(ValidationError) as error:
        Environment(_env_file=None)
    assert name.lower() in str(error.value)
    assert "CHANGE_ME" not in str(error.value)


@pytest.mark.parametrize("name", ["DJANGO_SECRET_KEY", "POSTGRES_PASSWORD"])
def test_requires_secret(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    """Sekret nie ma wartości domyślnej, więc bez niego backend nie startuje."""
    monkeypatch.delenv(name)
    with pytest.raises(ValidationError, match=name.lower()):
        Environment(_env_file=None)


@pytest.mark.parametrize("name", ["DJANGO_SECRET_KEY", "POSTGRES_PASSWORD"])
@pytest.mark.parametrize(("length", "is_accepted"), [(31, False), (32, True)])
def test_secret_has_at_least_32_characters(monkeypatch: pytest.MonkeyPatch, name: str, length: int, is_accepted: bool) -> None:
    """Spec 5: sekret ma co najmniej 32 znaki."""
    monkeypatch.setenv(name, "x" * length)
    if is_accepted:
        Environment(_env_file=None)
    else:
        with pytest.raises(ValidationError, match=name.lower()):
            Environment(_env_file=None)


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("POSTGRES_PORT", "nie-liczba"),
        ("POSTGRES_PORT", "65536"),
        ("ACCESS_TOKEN_LIFETIME_MINUTES", "-5"),
        ("DJANGO_LOG_LEVEL", "GLOSNO"),
    ],
)
def test_rejects_invalid_value_without_showing_it(monkeypatch: pytest.MonkeyPatch, name: str, value: str) -> None:
    """Zła wartość zatrzymuje start, a komunikat nazywa zmienną i nie pokazuje wartości."""
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError) as error:
        Environment(_env_file=None)
    assert name.lower() in str(error.value)
    assert value not in str(error.value)


def test_rejects_token_that_expires_immediately(monkeypatch: pytest.MonkeyPatch) -> None:
    """Czas życia tokena równy 0 zatrzymuje start, bo nikt nie mógłby się zalogować."""
    monkeypatch.setenv("ACCESS_TOKEN_LIFETIME_MINUTES", "0")
    with pytest.raises(ValidationError, match="access_token_lifetime_minutes"):
        Environment(_env_file=None)


def test_rejects_list_that_is_not_json(monkeypatch: pytest.MonkeyPatch) -> None:
    """Lista zapisana inaczej niż jako JSON zatrzymuje start z nazwą zmiennej i bez jej wartości."""
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")
    with pytest.raises(SettingsError) as error:
        Environment(_env_file=None)
    assert "cors_allowed_origins" in str(error.value)
    assert "localhost" not in str(error.value)


def test_rejects_unknown_key_in_env_file(tmp_path: Path) -> None:
    """Literówka w nazwie zmiennej w pliku env zatrzymuje start, zamiast po cichu zostawić wartość domyślną."""
    env_file = tmp_path / "env"
    env_file.write_text("CORS_ALLOWED_ORIGIN=wartosc-z-pliku", encoding="utf-8")
    with pytest.raises(ValidationError) as error:
        Environment(_env_file=env_file)
    assert "cors_allowed_origin" in str(error.value)
    assert "wartosc-z-pliku" not in str(error.value)
