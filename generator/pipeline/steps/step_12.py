import secrets
import shutil
from pathlib import Path

from generator.common.errors import GeneratorError
from generator.common.metadata import create_metadata
from generator.settings.config import STAGING_DIR, STAGING_METADATA_FILE_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step12:
    """
    Zarządza wykonaniem kroku 12: zapis ścieżki kopii tymczasowej w stagingu i kopia projektu do katalogu tymczasowego w katalogu docelowym.
    Ścieżka kopii trafia do stagingu przed kopiowaniem, żeby cleanup usunął częściową kopię także po zabiciu procesu.
    Katalog tymczasowy dostaje nazwę, której nie ma jeszcze w katalogu docelowym.
    Do kopii trafia cały staging poza plikiem z metadanymi runa.
    """

    def __init__(self, project_dir: Path):
        self.project_dir = project_dir

    def _create_temp_dir(self) -> Path:
        """
        Tworzy w katalogu docelowym pusty katalog tymczasowy o losowej nazwie i zwraca jego ścieżkę.
        Błąd systemu plików, np. istniejący katalog o tej nazwie albo brak uprawnień, zgłasza jako GeneratorError ze ścieżką katalogu.
        """
        temp_name = secrets.token_urlsafe(32)
        temp_dir_path = self.project_dir.parent / temp_name
        try:
            temp_dir_path.mkdir()
        except OSError as e:
            raise GeneratorError(f"Could not create temporary directory {temp_dir_path} in output directory: {e}") from e

        return temp_dir_path

    def _ignore_metadata_file(self, dir_path: str, names: list[str]) -> list[str]:
        """
        Zwraca nazwy plików, które kopia ma pominąć w danym katalogu stagingu.
        Pomija tylko plik z metadanymi runa w roocie stagingu, bo plik o tej nazwie w podkatalogu należy do projektu.
        """
        if Path(dir_path) == STAGING_DIR and STAGING_METADATA_FILE_NAME in names:
            return [STAGING_METADATA_FILE_NAME]

        return []

    def _copy_staging(self, temp_dir: Path) -> None:
        """
        Kopiuje cały staging do katalogu tymczasowego poza plikiem z metadanymi runa.
        Błąd systemu plików, np. brak miejsca na dysku, zgłasza jako GeneratorError ze ścieżką katalogu tymczasowego.
        """
        try:
            shutil.copytree(STAGING_DIR, temp_dir, dirs_exist_ok=True, ignore=self._ignore_metadata_file)
        except OSError as e:
            raise GeneratorError(f"Could not copy project to temporary directory {temp_dir}: {e}") from e

    def copy_project_to_temp(self) -> None:
        """
        Tworzy katalog tymczasowy, zapisuje jego ścieżkę w metadanych runa i kopiuje do niego staging.
        Ścieżka trafia do metadanych dopiero po utworzeniu katalogu, żeby cleanup nigdy nie usunął katalogu, którego nie utworzył ten run.
        """
        temp_dir_path = self._create_temp_dir()
        create_metadata(STAGING_DIR, temp_dir_path)
        self._copy_staging(temp_dir_path)

        logger.info("Copied project to temporary directory in output directory")
