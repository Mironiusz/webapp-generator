from generator.common.make import run_make
from generator.common.schema import ProjectPart
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step9:
    """Krok 9: testy frontendu i backendu."""

    def run_project_tests(self) -> None:
        """Uruchamia testy frontendu, a potem backendu."""
        run_make(STAGING_DIR, ProjectPart.FRONTEND, "test")
        run_make(STAGING_DIR, ProjectPart.BACKEND, "test")
        logger.info("Frontend and backend tests passed")
