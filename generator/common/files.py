import shutil
from pathlib import Path

from generator.common.errors import GeneratorError


def read_text_file(source_path: Path) -> str:
    """
    Czyta plik tekstowy w UTF-8.
    BOM na początku pliku jest pomijany.
    Błąd systemu plików i inne kodowanie niż UTF-8 zgłasza jako GeneratorError ze ścieżką pliku.
    """
    try:
        with open(source_path, encoding="utf-8-sig") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise GeneratorError(f"Could not read {source_path}: {e}") from e


def write_text_file(content: str, target_path: Path) -> None:
    """
    Zapisuje treść do pliku tekstowego w UTF-8.
    Końce linii są zawsze LF, żeby wynik nie zależał od systemu.
    Błąd systemu plików zgłasza jako GeneratorError ze ścieżką pliku.
    """
    try:
        with open(target_path, encoding="utf-8", mode="w", newline="\n") as f:
            f.write(content)
    except OSError as e:
        raise GeneratorError(f"Could not write to {target_path}: {e}") from e


def remove_dir(target_dir: Path) -> None:
    """
    Usuwa podany katalog albo nic nie robi, jeśli nie istnieje.
    Błąd systemu plików, np. plik zablokowany przez inny program, zgłasza jako GeneratorError ze ścieżką katalogu.
    """
    try:
        shutil.rmtree(target_dir)
    except FileNotFoundError:
        return
    except OSError as e:
        raise GeneratorError(f"Could not remove {target_dir}: {e}") from e
