from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from generator.common.schema import EnvName, EnvValue


def read_files(directory: Path) -> dict[str, bytes]:
    """Zwraca pliki katalogu i jego podkatalogów jako słownik ścieżka z ukośnikami / -> zawartość, żeby dało się porównać katalogi bajt w bajt niezależnie od systemu."""
    return {path.relative_to(directory).as_posix(): path.read_bytes() for path in directory.rglob("*") if path.is_file()}


def read_env(path: Path) -> dict[str, str]:
    """Zwraca zmienne pliku .env jako słownik nazwa -> wartość, bez pustych linii, żeby porównać zmienne niezależnie od formatowania pliku."""
    return dict(line.split("=", 1) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def unwrap_secrets(part_envs: Mapping[EnvName, EnvValue]) -> dict[str, str]:
    """Zwraca sekrety części z rozpakowanymi wartościami, żeby dało się je porównać ze zmiennymi odczytanymi z pliku."""
    return {name: value.get_secret_value() for name, value in part_envs.items()}


def read_compose(path: Path) -> Any:
    """Zwraca dane wczytane z docker-compose.yml, żeby porównać je niezależnie od formatowania pliku."""
    return yaml.safe_load(path.read_text(encoding="utf-8"))
