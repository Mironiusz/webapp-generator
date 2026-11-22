from __future__ import annotations

from pathlib import Path

import pytest

from generator.core.core import Core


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
def core(request) -> Core:
    """
    Zwraca Core z rejestrem wczytanym z testowych template packów, tak jak robi to run_generator() przed wczytaniem konfiguracji.
    Fixture fake_template_packs jest pobierany przez request, bo potrzebna jest tylko podmiana ścieżki do template packów, a nieużyty argument zgłasza ruff.
    """
    request.getfixturevalue("fake_template_packs")
    core = Core()
    core.available_packs = core._load_available_packs()
    return core


@pytest.fixture
def core_config_path(config_path: Path, monkeypatch) -> Path:
    """Patchuje CONFIG_FILE_PATH w Core ścieżką z config_path i ją zwraca, bo dopóki CLI jest mockiem, Core czyta plik konfiguracyjny tylko z tej stałej."""
    monkeypatch.setattr("generator.core.core.CONFIG_FILE_PATH", config_path)
    return config_path
