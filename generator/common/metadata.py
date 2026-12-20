import json
from pathlib import Path

from generator.common.errors import GeneratorError
from generator.common.files import read_text_file, write_text_file
from generator.settings.config import METADATA_TEMP_DIR_NAME, STAGING_METADATA_FILE_NAME


def create_metadata(staging_dir: Path, temp_dir: Path) -> None:
    """
    Zapisuje w stagingu ścieżkę katalogu tymczasowego.
    Podmienia gotowy plik, żeby przerwany zapis nie zostawił połowy metadanych.
    """
    metadata_path = staging_dir / STAGING_METADATA_FILE_NAME
    partial_path = metadata_path.with_name(f"{metadata_path.name}.partial")

    write_text_file(json.dumps({METADATA_TEMP_DIR_NAME: str(temp_dir)}, ensure_ascii=False), partial_path)
    try:
        partial_path.replace(metadata_path)
    except OSError as e:
        raise GeneratorError(f"Could not write to {metadata_path}: {e}") from e


def read_temp_dir(staging_dir: Path) -> Path | None:
    """Zwraca zapisaną ścieżkę katalogu tymczasowego albo None, gdy pliku nie ma."""
    metadata_path = staging_dir / STAGING_METADATA_FILE_NAME
    if not metadata_path.is_file():
        return None

    content = read_text_file(metadata_path)
    try:
        temp_dir = Path(json.loads(content)[METADATA_TEMP_DIR_NAME])
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise GeneratorError(f"Invalid metadata file {metadata_path}: {e}") from e

    if not temp_dir.is_absolute():
        raise GeneratorError(f"Invalid metadata file {metadata_path}: temporary directory path {temp_dir} is not absolute")

    return temp_dir
