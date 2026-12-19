from generator.common.compose import build_images
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step5:
    """Zarządza wykonaniem kroku 5: zbudowanie obrazów przez Docker Compose."""

    def build_images(self) -> None:
        """
        Buduje obrazy usług potrzebnych do uruchomienia projektu Docker Compose stagingu.
        Obrazy testowe pomija.
        Błąd Docker Compose, np. nieudany build, zgłasza jako GeneratorError z przyczyną.
        """
        build_images(STAGING_DIR)
        logger.info("Built images for project")
