"""Wspólna konfiguracja testów backendu.

Aplikacja czyta ustawienia już przy imporcie modułów, więc zmienne środowiskowe testów są ustawiane przed pierwszym importem z app.
Zmienne środowiskowe wygrywają z plikami .env i .env.local, dzięki czemu wynik testów nie zależy od lokalnej konfiguracji.
DATABASE__URL wskazuje plik w .cache/test, żeby żaden test nie dotknął lokalnej bazy app.db. Testy dostają własne bazy z fixtur.
"""

from __future__ import annotations

import os
from pathlib import Path

os.environ.update(
    {
        "ENVIRONMENT": "local",
        "AUTH__SECRET_KEY": "test-secret-key-for-pytest-only-0123456789abcdef0123456789abcdef",
        "AUTH__ALGORITHM": "HS256",
        "AUTH__TOKEN_LIFETIME_MIN": "60",
        "DATABASE__URL": "sqlite+aiosqlite:///" + (Path(__file__).resolve().parents[1] / ".cache" / "test" / "settings.db").as_posix(),
        "DATABASE__ECHO": "false",
        "LOG__FILE_PATH": str(Path(__file__).resolve().parents[1] / ".cache" / "test" / "backend.log"),
        "LOG__CONSOLE_LEVEL": "CRITICAL",
    }
)

import shutil
from collections.abc import AsyncIterator, Callable, Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.core.config import Settings, get_settings
from app.db.session import build_engine, build_orm_session_factory
from app.main import create_app


def sqlite_url(database_path: Path) -> str:
    """Zwraca adres pliku bazy SQLite w formacie, którego używa aplikacja."""
    return f"sqlite+aiosqlite:///{database_path.as_posix()}"


class Migrator:
    """Uruchamia migracje Alembica na wskazanym pliku bazy zamiast na bazie z ustawień."""

    def upgrade(self, database_path: Path, revision: str = "head") -> None:
        """Podnosi schemę bazy do podanej rewizji."""
        self._run(database_path, command.upgrade, revision)

    def downgrade(self, database_path: Path, revision: str) -> None:
        """Cofa schemę bazy do podanej rewizji."""
        self._run(database_path, command.downgrade, revision)

    @staticmethod
    def _run(database_path: Path, action: Callable[[Config, str], None], revision: str) -> None:
        """Wykonuje komendę Alembica z DATABASE__URL podmienionym na czas jej trwania.

        migrations/env.py bierze adres bazy z get_settings(), dlatego przed komendą i po niej cache ustawień jest czyszczony.
        """
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("DATABASE__URL", sqlite_url(database_path))
            get_settings.cache_clear()
            try:
                action(Config(toml_file=get_settings().database.alembic_config_path), revision)
            finally:
                get_settings.cache_clear()


@pytest.fixture(scope="session")
def migrator() -> Migrator:
    """Daje testom obiekt uruchamiający migracje na wskazanej bazie."""
    return Migrator()


@pytest.fixture(scope="session")
def migrated_database_template(tmp_path_factory: pytest.TempPathFactory, migrator: Migrator) -> Path:
    """Tworzy raz na sesję bazę po wszystkich migracjach, którą kopiują bazy poszczególnych testów."""
    database_path = tmp_path_factory.mktemp("template") / "app.db"
    migrator.upgrade(database_path)
    return database_path


@pytest.fixture
def database_path(tmp_path: Path, migrated_database_template: Path) -> Path:
    """Daje każdemu testowi własną, czystą bazę po migracjach."""
    path = tmp_path / "app.db"
    shutil.copyfile(migrated_database_template, path)
    return path


@pytest.fixture
def settings(database_path: Path) -> Settings:
    """Zwraca ustawienia testów z bazą testu zamiast bazy z DATABASE__URL."""
    base_settings = get_settings()
    database = base_settings.database.model_copy(update={"url": sqlite_url(database_path)})
    return base_settings.model_copy(update={"database": database})


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    """Daje klienta HTTP do aplikacji z bazą testu i uruchomionym lifespanem."""
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture
def verified_password_hashes(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Podsłuchuje weryfikację haseł w pwdlib i zwraca listę hashy, na których była liczona."""
    verified_hashes: list[str] = []
    original_verify = security.password_hash.verify

    def spy_verify(plain: str, hashed: str) -> bool:
        """Zapamiętuje hash, na którym liczona jest weryfikacja, i deleguje do pwdlib."""
        verified_hashes.append(hashed)
        return original_verify(plain, hashed)

    monkeypatch.setattr(security.password_hash, "verify", spy_verify)
    return verified_hashes


@pytest.fixture
async def db_session(settings: Settings) -> AsyncIterator[AsyncSession]:
    """Daje sesję ORM do bazy testu, zbudowaną tymi samymi funkcjami co w aplikacji."""
    engine = build_engine(settings.database)
    try:
        async with build_orm_session_factory(engine)() as session:
            yield session
    finally:
        await engine.dispose()
