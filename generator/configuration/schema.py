from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Literal

from pydantic import AfterValidator, StringConstraints

from generator.common.schema import EnvName, EnvValue, Port, ProjectPart, StrictModel

PROJECT_NAME_MAX_LENGTH = 127


def _ensure_absolute(path: Path) -> Path:
    """Odrzuca ścieżki, które nie są bezwzględne w systemie, na którym działa generator."""

    if not path.is_absolute():
        raise ValueError("Path must be absolute")

    return path


ProjectName = Annotated[str, StringConstraints(pattern=r"^[a-z](?:[a-z0-9_-]*[a-z0-9])?$", max_length=PROJECT_NAME_MAX_LENGTH)]
OutputDir = Annotated[Path, AfterValidator(_ensure_absolute)]


class ProjectConfig(StrictModel):
    """
    Sekcja project: nazwa projektu i katalog, w którym projekt powstanie.
    """

    name: ProjectName
    output_dir: OutputDir


class ConfigFile(StrictModel):
    """Konfiguracja wejściowa generatora w wersji 1 formatu."""

    version: Literal[1]
    project: ProjectConfig
    frontend: str
    backend: str
    ports: Mapping[ProjectPart, Port | None] = {}
    envs: Mapping[ProjectPart, Mapping[EnvName, EnvValue]] | None = {}


class NormalizedConfig(ConfigFile):
    """Konfiguracja znormalizowana generatora w wersji 1 formatu."""

    ports: Mapping[ProjectPart, Port]
    envs: Mapping[ProjectPart, Mapping[EnvName, EnvValue]]
