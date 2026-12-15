from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def fake_template_packs(monkeypatch) -> Path:
    """Patchuje ścieżkę do template packów ścieżką do testowych template packów."""
    fake_path = Path(__file__).resolve().parents[1] / "data" / "template_packs"
    monkeypatch.setattr("generator.registry.resolver.TEMPLATE_PACKS_PATH", fake_path)
    return fake_path


@pytest.fixture
def tmp_template_packs(tmp_path, monkeypatch) -> Path:
    """Patchuje ścieżkę do template packów pustym katalogiem tymczasowym."""
    monkeypatch.setattr("generator.registry.resolver.TEMPLATE_PACKS_PATH", tmp_path)
    return Path(tmp_path)


@pytest.fixture
def ports_data() -> dict[str, int]:
    """
    Zwraca poprawną sekcję ports pliku konfiguracyjnego z portami podanymi przez użytkownika dla frontend, backend i database.
    Porty różnią się od portów domyślnych z manifestów testowych packów, żeby dało się odróżnić port użytkownika od domyślnego.
    """
    return {"frontend": 3001, "backend": 8001, "database": 5433}


@pytest.fixture
def envs_data() -> dict[str, dict[str, str]]:
    """
    Zwraca poprawną sekcję envs pliku konfiguracyjnego z sekretami podanymi przez użytkownika dla frontend, backend i database.
    Nazwy sekretów są takie same jak w required_envs fixture'ów frontend_manifest_data i backend_db_manifest_data.
    """
    return {
        "frontend": {"NUXT_SESSION_PASSWORD": "user-frontend-secret-0123456789ab"},
        "backend": {"DJANGO_SECRET_KEY": "user-backend-secret-0123456789abc"},
        "database": {"POSTGRES_PASSWORD": "user-database-secret-0123456789ab"},
    }
