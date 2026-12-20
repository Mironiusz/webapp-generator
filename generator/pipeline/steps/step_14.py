from generator.common.files import remove_dir
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step14:
    """
    Krok 14: usunięcie katalogu stagingu.
    Błąd w tym kroku nie psuje generacji, bo projekt jest już na miejscu.
    """

    def remove_staging(self) -> None:
        """Usuwa katalog stagingu."""
        remove_dir(STAGING_DIR)
        logger.info("Removed staging directory")
