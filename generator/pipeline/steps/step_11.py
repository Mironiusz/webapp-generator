from generator.common.compose import remove_compose_project
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step11:
    """Zarządza wykonaniem kroku 11: zatrzymanie projektu i usunięcie jego zasobów Dockera."""

    def stop_project(self) -> None:
        """
        Zatrzymuje projekt Docker Compose stagingu i usuwa jego zasoby Dockera.
        Błąd Docker Compose zgłasza jako GeneratorError z przyczyną.
        """
        remove_compose_project(STAGING_DIR)
        logger.info("Stopped project and removed its Docker resources")
