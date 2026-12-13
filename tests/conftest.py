from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def frontend_manifest_data() -> dict[str, Any]:
    """Zwraca dane poprawnego manifestu packa frontendu ze wszystkimi polami z arch 13.4."""
    return {
        "name": "Test Frontend",
        "type": "frontend",
        "version": "0.0.1",
        "framework": {"name": "Nuxt", "version": "4.6.2"},
        "language": {"name": "TypeScript", "version": "7.0"},
        "stability": "alpha",
        "ports": {"frontend": 3000},
        "required_envs": {"frontend": ["NUXT_SESSION_PASSWORD"]},
    }


@pytest.fixture
def backend_db_manifest_data() -> dict[str, Any]:
    """Zwraca dane poprawnego manifestu packa backend-db ze wszystkimi polami z arch 13.4, w tym z opcjonalną sekcją database."""
    return {
        "name": "Test Backend DB",
        "type": "backend-db",
        "version": "0.0.1",
        "framework": {"name": "Django", "version": "6.1.2"},
        "language": {"name": "Python", "version": "3.13"},
        "database": {"engine": "PostgreSQL", "version": "18.6"},
        "stability": "alpha",
        "ports": {"backend": 8000, "database": 5432},
        "required_envs": {"backend": ["DJANGO_SECRET_KEY"], "database": ["POSTGRES_PASSWORD"]},
    }


@pytest.fixture
def config_data(tmp_path: Path) -> dict[str, Any]:
    """Zwraca dane poprawnego pliku konfiguracyjnego z samymi wymaganymi polami, z tmp_path jako katalogiem docelowym."""
    return {
        "version": 1,
        "project": {
            "name": "test_project",
            "output_dir": str(tmp_path),
        },
        "frontend": "test_frontend",
        "backend": "test_backend",
    }


@pytest.fixture
def config_path(tmp_path: Path) -> Path:
    """Zwraca ścieżkę do jeszcze nieistniejącego pliku config.yaml w tmp_path."""
    return tmp_path / "config.yaml"


@pytest.fixture
def output_dir_name() -> str:
    """Zwraca nazwę katalogu docelowego. Test może ją nadpisać przez parametrize, np. nazwą ze spacją."""
    return "output"


@pytest.fixture
def output_dir(tmp_path: Path, output_dir_name: str) -> Path:
    """Tworzy pusty katalog docelowy i zwraca jego ścieżkę."""
    path = tmp_path / output_dir_name
    path.mkdir()
    return path
