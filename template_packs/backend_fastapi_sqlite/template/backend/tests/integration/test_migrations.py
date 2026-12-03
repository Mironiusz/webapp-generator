from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING

from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine

from app.core.config import get_settings
from app.db.registry import Base

if TYPE_CHECKING:
    from tests.conftest import Migrator

USER_COLUMNS = {"id", "username", "email", "pass_hash", "is_active", "created_at", "updated_at"}


def _table_names(database_path: Path) -> set[str]:
    """Zwraca nazwy tabel zapisanych w pliku bazy."""
    with closing(sqlite3.connect(database_path)) as connection:
        rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
    return {name for (name,) in rows}


def test_migrations_create_users_table_with_contract_columns(database_path: Path) -> None:
    """KA-DATA-01 i KA-DATA-02: migracje tworzą tabelę users z kolumnami minimalnego modelu użytkownika."""
    with closing(sqlite3.connect(database_path)) as connection:
        columns = {row[1] for row in connection.execute("PRAGMA table_info(users)")}
    assert columns == USER_COLUMNS


def test_migrations_record_latest_revision(database_path: Path) -> None:
    """Sprawdza, że po migracjach baza jest na najnowszej rewizji, której wymaga /health/ready."""
    head = ScriptDirectory.from_config(Config(toml_file=get_settings().database.alembic_config_path)).get_current_head()
    with closing(sqlite3.connect(database_path)) as connection:
        revisions = [revision for (revision,) in connection.execute("SELECT version_num FROM alembic_version")]
    assert revisions == [head]


def test_models_match_migrations(database_path: Path) -> None:
    """Sprawdza, że modele i migracje się nie rozjechały, czyli autogenerate nie wygenerowałby żadnej zmiany."""
    engine = create_engine(f"sqlite:///{database_path.as_posix()}")
    try:
        with engine.connect() as connection:
            differences = compare_metadata(MigrationContext.configure(connection, opts={"compare_type": True}), Base.metadata)
    finally:
        engine.dispose()
    assert differences == []


def test_migrations_downgrade_to_base_and_upgrade_again(database_path: Path, migrator: Migrator) -> None:
    """Sprawdza, że migracje da się cofnąć do zera i wdrożyć ponownie."""
    migrator.downgrade(database_path, "base")
    assert "users" not in _table_names(database_path)

    migrator.upgrade(database_path)
    assert "users" in _table_names(database_path)
