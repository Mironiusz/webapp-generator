from generator.common.compose import start_containers
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step6:
    """Zarządza wykonaniem kroku 6: uruchomienie projektu przez Docker Compose."""

    def start_project(self) -> None:
        """
        Uruchamia w tle usługi projektu Docker Compose stagingu.
        Nie czeka, aż backend osiągnie stan healthy.
        Błąd Docker Compose, np. zajęty port albo nieudana migracja, zgłasza jako GeneratorError z komunikatem Docker Compose.
        """
        start_containers(STAGING_DIR)
        logger.info("Started project containers")
