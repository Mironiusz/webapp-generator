from generator.common.compose import remove_compose_project
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step11:
    """Krok 11: zatrzymanie projektu i usunięcie jego zasobów Dockera."""

    def stop_project(self) -> None:
        """Zatrzymuje projekt i usuwa jego zasoby Dockera."""
        remove_compose_project(STAGING_DIR)
        logger.info("Stopped project and removed its Docker resources")
