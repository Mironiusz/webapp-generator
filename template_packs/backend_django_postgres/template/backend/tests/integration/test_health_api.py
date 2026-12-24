import pytest
from django.core.management import call_command
from rest_framework.test import APIClient


@pytest.mark.django_db
class TestRunningDatabase:
    """Baza działa."""

    def test_database_is_up(self, api_client: APIClient) -> None:
        """KA-API-10: /health/db zwraca 200 i stan up."""
        response = api_client.get("/health/db")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database_status": "up"}

    def test_schema_is_ready(self, api_client: APIClient) -> None:
        """KA-API-11: po wszystkich migracjach /health/ready zwraca 200 i stan ready."""
        response = api_client.get("/health/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database_status": "up", "schema_status": "ready"}

    def test_schema_is_not_migrated(self, api_client: APIClient) -> None:
        """KA-API-11: bez jednej migracji /health/ready zwraca 503 i stan not_migrated."""
        call_command("migrate", "users", "zero", verbosity=0)
        response = api_client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "degraded", "database_status": "up", "schema_status": "not_migrated"}


def test_health_works_without_database_access(api_client: APIClient) -> None:
    """Spec 10.2: /health nie sięga do bazy. Pytest-django przerywa test bez znacznika django_db, który próbuje to zrobić."""
    response = api_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.usefixtures("unreachable_database")
class TestUnreachableDatabase:
    """Baza nie odpowiada."""

    def test_health_is_ok(self, api_client: APIClient) -> None:
        """Spec 10.2: /health zwraca 200 także bez bazy."""
        response = api_client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_database_is_down(self, api_client: APIClient) -> None:
        """KA-API-10: /health/db zwraca 503 i stan down."""
        response = api_client.get("/health/db")
        assert response.status_code == 503
        assert response.json() == {"status": "degraded", "database_status": "down"}

    def test_schema_is_unknown(self, api_client: APIClient) -> None:
        """KA-API-11: /health/ready zwraca 503 i stan unknown."""
        response = api_client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "degraded", "database_status": "down", "schema_status": "unknown"}
