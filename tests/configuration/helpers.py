from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from generator.common.schema import EnvName, EnvValue, ProjectPart
from generator.configuration.normalization import Normalizer
from generator.configuration.schema import ConfigFile, NormalizedConfig
from generator.configuration.validation import Validator
from generator.registry.schema import Manifest


def normalize_config(config_data: dict[str, Any], frontend_manifest_data: dict[str, Any], backend_manifest_data: dict[str, Any]) -> NormalizedConfig:
    """Normalizuje dane pliku konfiguracyjnego z danymi manifestów obu packów i zwraca znormalizowaną konfigurację."""
    config_file = ConfigFile.model_validate(config_data)
    frontend_manifest = Manifest.model_validate(frontend_manifest_data)
    backend_manifest = Manifest.model_validate(backend_manifest_data)

    return Normalizer(config_file, frontend_manifest, backend_manifest).run_normalization()


def validate_config(normalized_config_data: dict[str, Any]) -> None:
    """Waliduje dane znormalizowanej konfiguracji tak, jak robi to generator po normalizacji."""
    Validator(NormalizedConfig.model_validate(normalized_config_data), force=False).run_validation()


def get_secret_values(envs: Mapping[ProjectPart, Mapping[EnvName, EnvValue]]) -> dict[str, dict[str, str]]:
    """Zwraca sekcje zmiennych z rozpakowanymi wartościami sekretów, żeby dało się je porównać ze zwykłymi danymi testu."""
    return {str(part): {name: value.get_secret_value() for name, value in part_envs.items()} for part, part_envs in envs.items()}


def write_config_file(path: Path, data: dict[str, Any], encoding: str = "utf-8") -> None:
    """Zapisuje dane jako plik konfiguracyjny YAML w podanym kodowaniu, z polskimi znakami zapisanymi wprost."""
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding=encoding)


def _get_parent(data: dict[str, Any], path: str) -> tuple[dict[str, Any], str]:
    """
    Zwraca sekcję, w której leży pole wskazane ścieżką z kropkami, i nazwę tego pola.
    Ścieżkę można dzielić po kropce, bo żaden klucz konfiguracji nie zawiera kropki (spec 5).
    Brak sekcji po drodze kończy się KeyError, bo oznacza błąd w danych testu.
    """
    *sections, key = path.split(".")
    parent = data
    for section in sections:
        parent = parent[section]

    return parent, key


def set_field(data: dict[str, Any], path: str, value: Any) -> None:
    """Ustawia wartość pola wskazanego ścieżką z kropkami, np. project.name."""
    parent, key = _get_parent(data, path)
    parent[key] = value


def remove_field(data: dict[str, Any], path: str) -> None:
    """Usuwa pole wskazane ścieżką z kropkami, np. project.name."""
    parent, key = _get_parent(data, path)
    del parent[key]
