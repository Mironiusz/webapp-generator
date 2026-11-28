import json
import shutil
from pathlib import Path

import pytest

from generator.settings.config import METADATA_TEMP_DIR_NAME, STAGING_METADATA_FILE_NAME


@pytest.fixture
def staging_dir(tmp_path: Path) -> Path:
    """Tworzy katalog stagingu z plikami projektu w podkatalogach, jak po krokach 2 i 3, i zwraca jego ścieżkę."""
    path = tmp_path / "staging"
    for relative_path in ["backend/app/main.py", "backend/.env", "frontend/nuxt.config.ts"]:
        file_path = path / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(relative_path, encoding="utf-8")
    return path


@pytest.fixture
def output_dir_name() -> str:
    """Zwraca nazwę katalogu docelowego. Test może ją nadpisać przez parametrize, np. nazwą ze spacją."""
    return "output"


@pytest.fixture
def output_dir(tmp_path: Path, output_dir_name: str) -> Path:
    """Tworzy pusty katalog docelowy i zwraca jego ścieżkę."""
    path = tmp_path / output_dir_name
    path.mkdir()
    return path


@pytest.fixture
def temp_copy_dir(staging_dir: Path, output_dir: Path) -> Path:
    """
    Zapisuje w stagingu ścieżkę kopii tymczasowej i kopiuje do niej tylko backend, jak po błędzie albo przerwaniu w trakcie kroku 12, i zwraca ścieżkę kopii.
    Ścieżka jest zapisana tak jak w kroku 12, czyli jako ścieżka absolutna pod kluczem METADATA_TEMP_DIR_NAME w JSON w UTF-8.
    Polskie znaki nie są escapowane, bo to trudniejszy z dwóch wariantów zapisu JSON i wymusza odczyt w UTF-8.
    """
    path = output_dir / ".my_app.tmp"
    (staging_dir / STAGING_METADATA_FILE_NAME).write_text(json.dumps({METADATA_TEMP_DIR_NAME: str(path)}, ensure_ascii=False), encoding="utf-8")
    shutil.copytree(staging_dir / "backend", path / "backend")
    return path
