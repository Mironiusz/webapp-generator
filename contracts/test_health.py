def test_health_returns_ok(client):
    """Sprawdza, czy GET /health zwraca 200 i dokładnie body ze specyfikacji (KA-API-01)."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_db_returns_database_up(client):
    """Sprawdza, czy GET /health/db przy działającej bazie zwraca 200 i dokładnie body ze specyfikacji (KA-API-10)."""
    response = client.get("/health/db")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database_status": "up"}


def test_health_ready_returns_schema_ready(client):
    """Sprawdza, czy GET /health/ready po wdrożeniu migracji zwraca 200 i dokładnie body ze specyfikacji (KA-API-11)."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database_status": "up", "schema_status": "ready"}
