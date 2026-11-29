from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml


@pytest.fixture
def fake_template_packs(monkeypatch) -> Path:
    """Patchuje ścieżkę do template packów ścieżką do testowych template packów."""
    fake_path = Path(__file__).resolve().parents[1] / "data" / "template_packs"
    monkeypatch.setattr("generator.registry.resolver.TEMPLATE_PACKS_PATH", fake_path)
    return fake_path


@pytest.fixture
def tmp_template_packs(tmp_path: Path, monkeypatch) -> Path:
    """Patchuje ścieżkę do template packów pustym katalogiem tymczasowym."""
    monkeypatch.setattr("generator.registry.resolver.TEMPLATE_PACKS_PATH", tmp_path)
    return tmp_path


@pytest.fixture
def pack_factory(tmp_template_packs) -> Callable[[str, dict[str, Any]], None]:
    """Zwraca funkcję budującą pack na podstawie danych manifestu i nazwy packa"""

    def build_pack(pack_name, manifest_data) -> None:
        """Buduje pack na podstawie danych manifestu i nazwy packa, z pustą contribution do docker-compose.yml."""
        manifest_content = yaml.safe_dump(manifest_data, sort_keys=False, allow_unicode=True)

        pack_dir = tmp_template_packs / pack_name
        (pack_dir / "template").mkdir(parents=True)
        for part in manifest_data["ports"]:
            (pack_dir / "template" / part).mkdir()
        (pack_dir / "contributions").mkdir()
        (pack_dir / "contributions" / "docker-compose.yml").touch()
        (pack_dir / "manifest.yaml").write_text(manifest_content, encoding="utf-8")

    return build_pack


@pytest.fixture
def manifest_path(tmp_path) -> Path:
    """Zwraca ścieżkę do jeszcze nieistniejącego pliku manifest.yaml w pustym katalogu packa pack_a."""
    pack_dir = tmp_path / "pack_a"
    pack_dir.mkdir()
    return Path(pack_dir / "manifest.yaml")
