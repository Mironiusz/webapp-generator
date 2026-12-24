from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

Secret = Annotated[SecretStr, Field(min_length=32)]


class Environment(BaseSettings):
    """
    Zmienne środowiskowe backendu, sprawdzane przy starcie.
    Zmienna procesu wygrywa z .env.local, a .env.local z .env. Nieznany klucz w pliku jest błędem.
    """

    model_config = SettingsConfigDict(
        env_file=(BASE_DIR / ".env", BASE_DIR / ".env.local"),
        env_file_encoding="utf-8",
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    django_secret_key: Secret
    django_allowed_hosts: list[str] = ["localhost", "127.0.0.1", "backend"]
    django_log_level: LogLevel = "INFO"

    postgres_password: Secret
    postgres_host: str = "127.0.0.1"
    postgres_port: Annotated[int, Field(ge=1, le=65535)] = 5432

    cors_allowed_origins: list[str] = []
    access_token_lifetime_minutes: Annotated[int, Field(gt=0)] = 60
