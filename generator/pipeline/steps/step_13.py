from pathlib import Path

from generator.common.errors import GeneratorError
from generator.common.files import remove_dir
from generator.common.metadata import read_temp_dir
from generator.settings.config import STAGING_DIR, STAGING_METADATA_FILE_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step13:
    """
    Zarządza wykonaniem kroku 13: zmiana nazwy kopii tymczasowej na katalog projektu.
    Ścieżkę kopii krok odczytuje z metadanych runa w stagingu, bo zapisał ją tam krok 12.
    Istniejący katalog projektu, pusty albo potwierdzony przez użytkownika, jest usuwany dopiero tuż przed zmianą nazwy.
    Pozostałej zawartości katalogu docelowego krok nie zmienia.
    """

    def __init__(self, project_dir: Path):
        self.project_dir = project_dir

    def _rename_temp_dir(self, temp_dir: Path) -> None:
        """
        Zmienia nazwę kopii tymczasowej na katalog projektu.
        Błąd systemu plików, np. brak kopii pod zapisaną ścieżką, zgłasza jako GeneratorError ze ścieżkami kopii i katalogu projektu.
        """
        try:
            temp_dir.rename(self.project_dir)
        except OSError as e:
            raise GeneratorError(f"Could not rename {temp_dir} to {self.project_dir}: {e}") from e

    def rename_to_project_dir(self) -> None:
        """
        Przenosi zweryfikowany projekt z kopii tymczasowej do katalogu projektu.
        Brak ścieżki kopii w stagingu zgłasza jako GeneratorError, zanim usunie istniejący katalog projektu.
        """
        temp_dir = read_temp_dir(STAGING_DIR)
        if temp_dir is None:
            raise GeneratorError(f"No {STAGING_METADATA_FILE_NAME} in {STAGING_DIR}")

        remove_dir(self.project_dir)
        self._rename_temp_dir(temp_dir)
        logger.info("Renamed copy to project directory")
