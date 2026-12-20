import secrets
import shutil
from pathlib import Path

from generator.common.errors import GeneratorError
from generator.common.metadata import create_metadata
from generator.settings.config import STAGING_DIR, STAGING_METADATA_FILE_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step12:
    """Krok 12: kopia projektu do katalogu tymczasowego w katalogu docelowym."""

    def __init__(self, project_dir: Path):
        self.project_dir = project_dir

    def _create_temp_dir(self) -> Path:
        """Tworzy w katalogu docelowym katalog tymczasowy o losowej nazwie."""
        temp_name = secrets.token_urlsafe(32)
        temp_dir_path = self.project_dir.parent / temp_name
        try:
            temp_dir_path.mkdir()
        except OSError as e:
            raise GeneratorError(f"Could not create temporary directory {temp_dir_path} in output directory: {e}") from e

        return temp_dir_path

    def _ignore_metadata_file(self, dir_path: str, names: list[str]) -> list[str]:
        """
        Pomija w kopii plik z metadanymi runa.
        Tylko ten z roota stagingu, bo plik o tej nazwie w podkatalogu należy do projektu.
        """
        if Path(dir_path) == STAGING_DIR and STAGING_METADATA_FILE_NAME in names:
            return [STAGING_METADATA_FILE_NAME]

        return []

    def _copy_staging(self, temp_dir: Path) -> None:
        """Kopiuje staging bez pliku z metadanymi runa."""
        try:
            shutil.copytree(STAGING_DIR, temp_dir, dirs_exist_ok=True, ignore=self._ignore_metadata_file)
        except OSError as e:
            raise GeneratorError(f"Could not copy project to temporary directory {temp_dir}: {e}") from e

    def copy_project_to_temp(self) -> None:
        """
        Kopiuje staging do katalogu tymczasowego.
        Ścieżkę zapisuje dopiero po jego utworzeniu, inaczej cleanup mógłby usunąć cudzy katalog.
        """
        temp_dir_path = self._create_temp_dir()
        create_metadata(STAGING_DIR, temp_dir_path)
        self._copy_staging(temp_dir_path)

        logger.info("Copied project to temporary directory in output directory")
