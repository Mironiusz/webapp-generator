from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from generator.registry.schema import Manifest, TemplatePack

SECRET_VALUE = "test-secret-value-0123456789abcdef"


@pytest.fixture
def repo_dir_name() -> str:
    """Zwraca nazwę katalogu repozytorium gita z template packami. Test może ją nadpisać przez parametrize, np. nazwą ze spacją."""
    return "repo"


@pytest.fixture
def git_repo(tmp_path: Path, monkeypatch, repo_dir_name: str) -> Path:
    """
    Zwraca katalog świeżego repozytorium gita w tmp_path, w którym leżą template packi, tak jak w repozytorium generatora.
    Git nie czyta globalnej ani systemowej konfiguracji użytkownika, bo np. globalny .gitignore zmieniłby, które pliki git ignoruje.
    """
    global_config = tmp_path / "gitconfig"
    global_config.touch()
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(global_config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    repo_dir = tmp_path / repo_dir_name
    subprocess.run(["git", "init", "--quiet", str(repo_dir)], check=True, capture_output=True)
    return repo_dir


@pytest.fixture
def git_pack_factory(git_repo: Path) -> Callable[[str, dict[str, Any]], TemplatePack]:
    """Zwraca funkcję budującą w repozytorium git_repo pack z pustymi katalogami części i contributions oraz zwracającą jego TemplatePack, tak jak zwraca go rejestr."""

    def build_pack(pack_name: str, manifest_data: dict[str, Any]) -> TemplatePack:
        """Buduje pack o podanej nazwie z katalogami części z portów manifestu i zwraca jego TemplatePack."""
        pack_dir = git_repo / pack_name
        template_dir = pack_dir / "template"
        for part in manifest_data["ports"]:
            (template_dir / part).mkdir(parents=True)
        (pack_dir / "contributions").mkdir()

        return TemplatePack(name=pack_name, path=template_dir, manifest=Manifest.model_validate(manifest_data))

    return build_pack


@pytest.fixture
def pack_file_factory() -> Callable[..., None]:
    """
    Zwraca funkcję tworzącą pliki w katalogu template packa pod ścieżkami względnymi od katalogu template, np. backend/main.py.
    Domyślnie pliki trafiają też do indeksu gita, czyli są śledzone, a z tracked=False zostają nowymi plikami, których git jeszcze nie zna.
    """

    def create_files(template_pack: TemplatePack, paths: list[str], tracked: bool = True) -> None:
        """Tworzy pliki pod podanymi ścieżkami i, jeśli mają być śledzone, dodaje je do indeksu gita."""
        for path in paths:
            file_path = template_pack.path / path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(path, encoding="utf-8")

        if tracked:
            subprocess.run(["git", "-C", str(template_pack.path), "add", "--", *paths], check=True, capture_output=True)

    return create_files


@pytest.fixture
def available_packs(git_pack_factory, config_data, frontend_manifest_data, backend_db_manifest_data) -> dict[str, TemplatePack]:
    """
    Zwraca rejestr z packiem frontendu i packiem backend-db pod nazwami wybranymi w config_data, zbudowanymi w repozytorium git_repo.
    Pack backend-db ma katalogi backend i database, a katalogi części są puste, więc pliki dodaje dopiero test.
    """
    frontend, backend = config_data["frontend"], config_data["backend"]

    return {frontend: git_pack_factory(frontend, frontend_manifest_data), backend: git_pack_factory(backend, backend_db_manifest_data)}


@pytest.fixture
def normalized_config_data(config_data, frontend_manifest_data, backend_db_manifest_data) -> dict[str, Any]:
    """
    Zwraca dane poprawnej znormalizowanej konfiguracji z portami domyślnymi z manifestów obu packów i sekretami z ich required_envs.
    Plan tylko przenosi porty i sekrety z konfiguracji (arch 11.2), więc wszystkie sekrety mają tę samą stałą wartość.
    """
    required_envs = {**frontend_manifest_data["required_envs"], **backend_db_manifest_data["required_envs"]}

    return {
        **config_data,
        "ports": {**frontend_manifest_data["ports"], **backend_db_manifest_data["ports"]},
        "envs": {part: dict.fromkeys(names, SECRET_VALUE) for part, names in required_envs.items()},
    }
