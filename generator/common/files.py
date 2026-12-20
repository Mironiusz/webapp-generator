import shutil
from pathlib import Path

from generator.common.errors import GeneratorError


def read_text_file(source_path: Path) -> str:
    """Czyta plik tekstowy w UTF-8 i pomija BOM."""
    try:
        with open(source_path, encoding="utf-8-sig") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise GeneratorError(f"Could not read {source_path}: {e}") from e


def write_text_file(content: str, target_path: Path) -> None:
    """Zapisuje tekst w UTF-8, zawsze z końcami linii LF."""
    try:
        with open(target_path, encoding="utf-8", mode="w", newline="\n") as f:
            f.write(content)
    except OSError as e:
        raise GeneratorError(f"Could not write to {target_path}: {e}") from e


def remove_dir(target_dir: Path) -> None:
    """Usuwa katalog, a jeśli go nie ma, nic nie robi."""
    try:
        shutil.rmtree(target_dir)
    except FileNotFoundError:
        return
    except OSError as e:
        raise GeneratorError(f"Could not remove {target_dir}: {e}") from e
