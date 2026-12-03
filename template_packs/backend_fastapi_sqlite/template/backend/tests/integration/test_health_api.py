from pathlib import Path

import pytest
from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    """KA-API-01: /health odpowiada 200 i statusem ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_db_returns_up(client: TestClient) -> None:
    """KA-API-10: /health/db przy działającej bazie odpowiada 200 i database_status up."""
    response = client.get("/health/db")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database_status": "up"}


def test_health_ready_returns_ready(client: TestClient) -> None:
    """KA-API-11: /health/ready po wszystkich migracjach odpowiada 200 i schema_status ready."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database_status": "up", "schema_status": "ready"}


class TestDatabaseWithoutMigrations:
    """Baza odpowiada, ale nie ma na niej żadnej migracji."""

    @pytest.fixture
    def database_path(self, tmp_path: Path) -> Path:
        """Podmienia bazę testu na pusty plik SQLite bez migracji."""
        path = tmp_path / "empty.db"
        path.touch()
        return path

    def test_health_ready_returns_not_migrated(self, client: TestClient) -> None:
        """KA-API-11: /health/ready przed migracjami odpowiada 503 i schema_status not_migrated."""
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "degraded", "database_status": "up", "schema_status": "not_migrated"}


class TestUnreachableDatabase:
    """Plik bazy leży w nieistniejącym katalogu, więc SQLite nie może go otworzyć."""

    @pytest.fixture
    def database_path(self, tmp_path: Path) -> Path:
        """Podmienia bazę testu na ścieżkę, której SQLite nie otworzy."""
        return tmp_path / "missing" / "app.db"

    def test_health_does_not_check_database(self, client: TestClient) -> None:
        """Spec 10.2: /health nie sprawdza bazy, więc odpowiada 200 także bez niej."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_health_db_returns_down(self, client: TestClient) -> None:
        """KA-API-10: /health/db przy niedziałającej bazie odpowiada 503 i database_status down."""
        response = client.get("/health/db")
        assert response.status_code == 503
        assert response.json() == {"status": "degraded", "database_status": "down"}

    def test_health_ready_returns_down_and_unknown(self, client: TestClient) -> None:
        """KA-API-11: /health/ready przy niedziałającej bazie odpowiada 503, database_status down i schema_status unknown."""
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "degraded", "database_status": "down", "schema_status": "unknown"}
