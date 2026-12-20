from generator.common.compose import start_containers
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step6:
    """Krok 6: uruchomienie projektu przez Docker Compose."""

    def start_project(self) -> None:
        """Uruchamia projekt w tle, a na backend czeka dopiero krok 7."""
        start_containers(STAGING_DIR)
        logger.info("Started project containers")
