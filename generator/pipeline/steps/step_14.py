from generator.common.files import remove_dir
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step14:
    """
    Zarządza wykonaniem kroku 14: usunięcie katalogu stagingu.
    Po kroku 13 projekt jest już w katalogu projektu, więc błąd albo przerwanie w tym kroku nie oznacza nieudanej generacji, a staging próbuje wtedy usunąć cleanup uruchomiony przez core.
    """

    def remove_staging(self) -> None:
        """
        Usuwa katalog stagingu razem z projektem i plikiem z metadanymi runa.
        Błąd systemu plików, np. plik w stagingu otwarty przez inny program, zgłasza jako GeneratorError ze ścieżką stagingu.
        """
        remove_dir(STAGING_DIR)
        logger.info("Removed staging directory")
